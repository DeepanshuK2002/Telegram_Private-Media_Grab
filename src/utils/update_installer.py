"""Stage a downloaded update, swap the running exe and restart the app.

Shared by the Settings > Updates section and the tray auto-update flow so both
install exactly the same way.
"""
import os
import sys
import subprocess


def is_frozen() -> bool:
    """True when running as the packaged exe (the only case we can swap in place)."""
    return bool(getattr(sys, 'frozen', False) and sys.executable)


def stage_and_install(downloaded_path):
    """Install a downloaded update and prepare the app restart.

    Returns (ok, message). On success the caller must quit the app: a hidden
    updater script waits for the exit, replaces the exe and relaunches it."""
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

    # Build a hidden updater: wait for app exit -> swap exe -> relaunch
    try:
        bat_path = os.path.join(exe_dir, "install_update.bat")
        bat = (
            '@echo off\r\n'
            'timeout /t 3 /nobreak >nul\r\n'
            f'copy /y "{staged}" "{exe}" >nul\r\n'
            f'if exist "{staged}" del /f /q "{staged}"\r\n'
            'del /f /q "%~f0"\r\n'
            f'start "" "{exe}"\r\n'
        )
        with open(bat_path, "w", encoding="ascii", errors="ignore") as f:
            f.write(bat)

        vbs_path = os.path.join(exe_dir, "install_update.vbs")
        vbs = (
            'Set sh = CreateObject("WScript.Shell")\r\n'
            f'sh.Run "{bat_path}", 0, False\r\n'
        )
        with open(vbs_path, "w", encoding="ascii", errors="ignore") as f:
            f.write(vbs)

        subprocess.Popen(["wscript", vbs_path], close_fds=True)
    except Exception as e:
        return False, f"Could not launch updater: {e}"

    return True, "Update will install in a few seconds. The app will restart automatically."
