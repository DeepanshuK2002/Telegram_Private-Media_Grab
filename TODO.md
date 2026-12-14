# 🚀 TG Private Grab - v3.0 Roadmap Plan

> [!IMPORTANT]
> **We are currently focusing entirely on stabilizing and improving the robustness of existing features.** 
> If you have ideas or suggestions for new features, please join our [GitHub Discussions (Ideas)](https://github.com/DeepanshuK2002/Telegram_Private-Media_Grab/discussions/categories/ideas) instead of opening an issue. 

This document tracks the vision and high-level goals for the major **v3.0.0** release.

---

## ⚡ Core Engine & Performance
- [ ] **Segmented Multi-Connection**: Implement 8-16 parallel chunks per file for maximum throughput.
- [ ] **Auto-Cloud Synchronization**: Direct upload integration for **Google Drive, Dropbox, and OneDrive**.
- [ ] **External Engine Support**: Built-in support for of-loading tasks to **Aria2 or JDownloader 2**.
- [ ] **Anti-Flood Smart Pacing**: Intelligent traffic management to avoid Telegram's "Flood Wait" limits.

## 🎨 Visual & UI/UX Excellence
- [ ] **Media Preview Gallery View**: High-resolution grid-based thumbnail browser for easier selection.
- [ ] **Built-in Media Player**: Native player for previewing videos, music, and voice notes within the app.
- [ ] **Global Floating Mini-Widget**: Minimalist draggable overlay for tracking progress while the app is hidden.
- [ ] **Theme Personalization Engine**: Full custom `.qss` theme support and a primitive "Theme Creator" UI.

## 🔍 Advanced Content Discovery
- [ ] **Universal Global Search**: SQLite FTS5-powered keyword search across **ALL** previously fetched channel history.
- [ ] **AI Smart Renaming**: Lightweight local NLP to auto-rename files based on message context and captions.
- [ ] **Regex-Based Auto-Filters**: Create "Watcher" rules for automated file categorization and filtering.
- [ ] **Visual Duplicate Detection**: AI-powered similarity check to prune near-identical image downloads.

## 🤖 Automation & Scheduling
- [ ] **Download Scheduler**: Set custom "Active Windows" (e.g., 2 AM – 6 AM) for automated night downloads.
- [ ] **Auto-Join/Fetch/Leave Mode**: Provide a join link; app handles the rest and leaves the channel automatically.
- [ ] **Post-Download FFmpeg Pipeline**: Auto-convert `.ogg` to `.mp3` or `.mkv` to `.mp4` after completion.
- [ ] **Remote Web Dashboard**: Secure local web access to manage tasks from a mobile device or another PC.

## 🛡️ Management & Security
- [ ] **Dynamic Path Templating v2**: Advanced pathing, e.g., `/{category}/{year}/{month}/{msg_id}_{filename}.{ext}`.
- [ ] **Auto-Cleanup & Storage Rules**: Policies to maintain storage limits (e.g., "Keep only the last 100GB").
- [ ] **Mass Forwarding Engine**: Forward selected media batches to "Saved Messages" instead of downloading.
- [ ] **Python Plugin API**: Hook system for community-made filters and post-processing scripts.

---

## ✅ Roadmap

- **Current Version**: 2.9.5
- **Completed in v2.9.5**:
  - [x] **Channel Switching Fix**: Opening another channel in Explore no longer leaves the right panel stuck on the previous one. A dangling `QListWidgetItem` reference after list refreshes aborted the click handler; stale items are now guarded and the active highlight is restored on re-render.
- **Completed in v2.9.4**:
  - [x] **Pin Persistence Fix**: Pinned channels no longer lose their pin after reopening or refreshing. The same channel could be cached twice (with/without the `-100` id prefix) and a pin was saved on only one row; ids are now canonicalized, duplicate cache entries are merged (pinned wins), pin/unpin updates every id variant, and the channel list re-renders safely after a pin toggle.
- **Completed in v2.9.3**:
  - [x] **Startup Crash Fix**: Fixed a `NameError: name 'version' is not defined` in `MainWindow.setup_ui` that prevented the app from opening on 2.9.1/2.9.2.
- **Completed in v2.9.2**:
  - [x] **Reliable One-Click Updates**: The updater now waits for the app process to actually exit (instead of a fixed 3-second sleep), swaps the exe with an atomic rename + move with retries, relaunches the new version and logs failures to `%APPDATA%\TGPrivateGrab\update_install.log` (fixes the "Windows Script Host: cannot find the file" error where the update was silently discarded).
  - [x] **Automatic GitHub Builds**: Pushing a `v*` tag now builds the Windows `.exe` on GitHub Actions and attaches it to the release automatically.
- **Completed in v2.9.1**:
  - [x] **In-App Update Center**: New **Settings → Updates** section checks GitHub Releases for new versions, shows "New version available" with one-click **Update Now** (downloads, installs and restarts automatically) — no need to visit the repository.
- **Completed in v2.9.0**:
  - [x] **Caption-Based Card Titles**: Video and file cards now show the caption/text the user typed when uploading on Telegram instead of the raw filename (falls back to the filename when no caption exists), across the explore feed, media browser grid/list and preview dialog.
  - [x] **Caption Persistence**: Captions are cached in SQLite so offline/cached cards display the uploaded text too; media search still matches both caption and real filename.
  - [x] **Login Survives Updates**: Credentials, settings and Telegram session files now live in `%APPDATA%\TGPrivateGrab` (auto-migrated from the app folder), so the user stays logged in after an update, folder move or reinstall.
- **Completed in v2.8.2**:
  - [x] **Resuming Stall Fix**: Added 25s MTProto request timeouts and retry recovery to prevent worker coroutines and concurrency slots from hanging indefinitely.
  - [x] **Complete `.part` Finalization**: Instant detection and atomic replacement of full-sized `.part` files with Windows file-lock retry handling.
  - [x] **Byte-Range Resumable Chunk Tracking**: Lightweight `.part.meta` chunk-state sidecars for clean interrupted download resumption.
  - [x] **Deduplication Stability**: Preserved in-progress `.part` candidate names without runaway `(2)`, `(3)` duplicate suffix increments.
  - [x] **Verify & Persistence Reconciliation**: Reconciled database completion states against filesystem with one-click Resume re-downloading.
- **Completed in v2.8.1**:
  - [x] **Concurrent Duplicate Renaming Fix**: In-flight file reservation & `.part` collision prevention.
  - [x] **Configurable Moved/Deleted Files Re-download**: User setting to preserve completion state when moving files.
  - [x] **FastTelethon Error Cleanup**: Clean up broken/orphaned `.part` files on failure or cancellation.
- **Completed in v2.8.0**:
  - [x] **File Manager**: Dedicated Files tab to manage the download list, search, filter, open files/folders, and delete items from history or disk.
  - [x] **FastTelethon Parallel Downloader**: 4-worker chunk streaming (512KB chunks) for turbo download speeds.
  - [x] **Re-downloading Deleted Files**: Automatic physical disk presence verification.
  - [x] **Publication Date Filename Prefixing**: Date-based media naming and clean untitled video/photo naming.
  - [x] **Custom Folder Naming**: Support `{username}` and `{channel_id}` placeholders in the download path template.
  - [x] **Forum Auto-separation**: Option to automatically download all topics from a forum into separate subfolders named after the topics when the main channel ID is provided.
- **Next Milestone**: 3.0.0 (The Media Operating System)