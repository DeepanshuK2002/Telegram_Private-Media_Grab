"""Stage a downloaded update, swap the running exe and restart the app.

Shared by the Settings > Updates section and the tray auto-update flow so both
install exactly the same way.

The old implementation used a self-deleting .bat launched by a .vbs with a
fixed 3 second wait. If the app took longer to exit (active downloads, tray
cleanup) the copy failed silently and the update was deleted. Here a small
PowerShell updater waits for the real process to exit, swaps the exe with an
atomic rename + move (with retries) and relaunches it. Failures are logged to
%APPDATA%\\TGPrivateGrab\\update_install.log and the staged update is kept.
"""
import os
import sys
import subprocess


def is_frozen() -> bool:
    """True when running as the packaged exe (the only case we can swap in place)."""
    return bool(getattr(sys, 'frozen', False) and sys.executable)


_UPDATER_SCRIPT = r'''param(
    [int]$AppPid,
    [string]$TargetExe,
    [string]$StagedExe,
    [string]$LogPath
)
$ErrorActionPreference = 'Stop'

function Write-Log([string]$Message) {
    try {
        Add-Content -LiteralPath $LogPath -Value ("{0} {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Message) -ErrorAction SilentlyContinue
    } catch { }
}

Write-Log "Updater started (pid=$AppPid, target=$TargetExe, staged=$StagedExe)"

# 1. Wait for the app to exit (max 180 s) instead of a fixed sleep
$deadline = (Get-Date).AddSeconds(180)
while ((Get-Date) -lt $deadline) {
    if (-not (Get-Process -Id $AppPid -ErrorAction SilentlyContinue)) { break }
    Start-Sleep -Milliseconds 500
}
if (Get-Process -Id $AppPid -ErrorAction SilentlyContinue) {
    Write-Log "App still running after 180 s - aborting (update kept)"
    exit 1
}
Start-Sleep -Seconds 1

# 2. Swap the exe: rename old -> move new in place, retry while it is locked.
#    Rename + move is atomic, so the app is never left with a half-copied exe.
$backup = "$TargetExe.old"
$installed = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        if (Test-Path -LiteralPath $backup) { Remove-Item -LiteralPath $backup -Force -ErrorAction Stop }
        Rename-Item -LiteralPath $TargetExe -NewName (Split-Path -Leaf $backup) -ErrorAction Stop
        try {
            Move-Item -LiteralPath $StagedExe -Destination $TargetExe -ErrorAction Stop
            $installed = $true
            break
        } catch {
            # Restore the original exe so the app is never left missing
            if ((Test-Path -LiteralPath $backup) -and -not (Test-Path -LiteralPath $TargetExe)) {
                Rename-Item -LiteralPath $backup -NewName (Split-Path -Leaf $TargetExe) -ErrorAction SilentlyContinue
            }
            throw
        }
    } catch {
        Write-Log ("Attempt {0} failed: {1}" -f ($i + 1), $_.Exception.Message)
        Start-Sleep -Seconds 1
    }
}

if (-not $installed) {
    if (-not (Test-Path -LiteralPath $TargetExe) -and (Test-Path -LiteralPath $backup)) {
        Rename-Item -LiteralPath $backup -NewName (Split-Path -Leaf $TargetExe) -ErrorAction SilentlyContinue
    }
    Write-Log "Update failed - keeping staged file for a retry"
    exit 1
}

# 3. Relaunch the new version and clean up
try {
    Start-Process -FilePath $TargetExe -WorkingDirectory (Split-Path -Parent $TargetExe)
} catch {
    Write-Log ("Relaunch failed: " + $_.Exception.Message)
}
Start-Sleep -Seconds 2
try { if (Test-Path -LiteralPath $backup) { Remove-Item -LiteralPath $backup -Force -ErrorAction SilentlyContinue } } catch { }
Write-Log "Update installed successfully"

# 4. Self-delete (best effort)
try { Remove-Item -LiteralPath $PSCommandPath -Force -ErrorAction SilentlyContinue } catch { }
'''


def _updater_script_path(exe_dir: str) -> str:
    """Write the PowerShell updater next to the exe and return its path."""
    path = os.path.join(exe_dir, "install_update.ps1")
    with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(_UPDATER_SCRIPT)
    return path


def _log_path() -> str:
    try:
        from resource_utils import get_data_dir
        return os.path.join(get_data_dir(), "update_install.log")
    except Exception:
        return os.path.join(os.environ.get("TEMP", "."), "update_install.log")


def stage_and_install(downloaded_path):
    """Install a downloaded update and prepare the app restart.

    Returns (ok, message). On success the caller must quit the app: a hidden
    updater waits for the exit, swaps the exe and relaunches it."""
    if not is_frozen():
        return False, (f"New version downloaded to:\n{downloaded_path}\n\n"
                       "Restart the app from source to pick it up.")

    if not os.path.exists(downloaded_path):
        return False, "Update file is missing."

    exe = sys.executable
    exe_dir = os.path.dirname(exe)
    staged = os.path.join(exe_dir, "TGPrivateGrab-Update.exe")
    try:
        if os.path.exists(staged):
            os.remove(staged)
        os.replace(downloaded_path, staged)
    except Exception as e:
        return False, f"Could not stage the update: {e}"

    # Remove leftovers from the old .bat/.vbs updater (source of the
    # "Windows Script Host: cannot find the file" error)
    for old in ("install_update.bat", "install_update.vbs"):
        try:
            old_path = os.path.join(exe_dir, old)
            if os.path.exists(old_path):
                os.remove(old_path)
        except Exception:
            pass

    try:
        ps1_path = _updater_script_path(exe_dir)
        powershell = os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"),
            "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
        if not os.path.exists(powershell):
            powershell = "powershell"
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        subprocess.Popen(
            [
                powershell, "-NoProfile", "-NonInteractive",
                "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
                "-File", ps1_path,
                "-AppPid", str(os.getpid()),
                "-TargetExe", exe,
                "-StagedExe", staged,
                "-LogPath", _log_path(),
            ],
            close_fds=True,
            creationflags=creationflags,
        )
    except Exception as e:
        return False, f"Could not launch updater: {e}"

    return True, "Update will install in a few seconds. The app will restart automatically."
