# Steam Idler

A professional-grade Material 3 cross-platform dashboard designed to manage multiple Steam game sessions simultaneously for hour-tracking and card drops.

## 🚀 Key Features
- **Cross-Platform Support**: Dynamic library loading for Windows (.dll) and Linux (.so).
- **Material 3 Design**: Clean, minimalist UI with real-time system metrics.
- **Process Orchestration**: Headless subprocess management with automated cleanup.
- **Search Engine**: Local $O(1)$ cache of 100,000+ AppIDs for instant name-to-ID lookup.
- **Persistence**: Auto-saves and restores sessions via JSON state management.

## 🛠️ Tech Stack
- **Language**: Python 3.x
- **GUI Framework**: CustomTkinter (Material 3)
- **APIs**: Steamworks SDK (C-types interfacing)
- **Monitoring**: Psutil (System impact analytics)

## 📦 Installation
1. Clone the repository.
2. Install dependencies: `pip install customtkinter psutil pystray keyboard pillow requests`
3. Place `steam_api64.dll` (Windows) or `libsteam_api.so` (Linux) in the root directory.
4. Run: `python main.py`

## 🛡️ Skills Demonstrated
- **Multithreading**: Separate threads for GUI, System Tray, and Metrics.
- **Architectural Patterns**: Separated logic into Core (Engine/Persistence) and UI (Components/Theme).
- **Defensive Programming**: Robust error logging and circular dependency resolution.