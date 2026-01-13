import ctypes
import sys
import os
import time
import subprocess
from datetime import timedelta
from typing import Dict, Any

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QScrollArea, QSystemTrayIcon, QMenu)
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QIcon, QAction

# Import Modular Logic
from logic.search_engine import GameSearch
from logic.managers import SettingsManager, SessionManager
# Import Modular Views (PySide6 Standardized)
from views.search_view import SearchView
from views.worker_view import WorkerModule
from views.log_view import LogView
from views.system_view import SystemView

class OmnipotentIdler(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 1. Logic Layer Initialization
        self.settings = SettingsManager()
        self.session = SessionManager()
        self.engine = GameSearch()
        
        # 2. State & Config
        # We use .get() to guarantee an integer value for max_idlers
        self.max_instances = self.settings.get("max_idlers", 32)
        self.workers: Dict[int, Dict[str, Any]] = {}
        
        # 3. Setup Material 3 UI
        self._setup_window()
        self._init_ui()
        self._create_tray()
        
        # 4. High-Performance Heartbeat (1Hz for UI stability)
        self.heartbeat = QTimer(self)
        self.heartbeat.timeout.connect(self._ui_sync_loop)
        self.heartbeat.start(1000)

        # 5. Deferred Loading (Ensures window opens in <200ms)
        QTimer.singleShot(300, self._load_session)
        self.log_ui.log("CORE SYSTEM INITIALIZED", "SYS")
        
        self.watchdog_timer = QTimer(self)
        self.watchdog_timer.timeout.connect(self._watchdog_check)
        self.watchdog_timer.start(30000)
        
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 | 0x00000040)

    def _setup_window(self):
        self.setWindowTitle("OMNIPOTENT IDLER [V6-PRO]")
        self.resize(1350, 850)
        # Apply Material 3 Vanta-Tonal background
        self.setStyleSheet("QMainWindow { background-color: #050505; }")

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(15, 15, 15, 15)
        root_layout.setSpacing(15)

        # LEFT COLUMN: Search & Logs (2:1 Ratio)
        left_col = QVBoxLayout()
        self.search_ui = SearchView(self, self.engine, self._spawn_worker)
        self.log_ui = LogView(self)
        left_col.addWidget(self.search_ui, 2)
        left_col.addWidget(self.log_ui, 1)

        # RIGHT COLUMN: Active Workers & System Control
        right_col = QVBoxLayout()
        
        # Worker Scroll Area (M3 Styled)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        self.worker_container = QWidget()
        self.worker_layout = QVBoxLayout(self.worker_container)
        self.worker_layout.setAlignment(Qt.AlignTop)
        self.worker_layout.setSpacing(10)
        self.scroll.setWidget(self.worker_container)
        
        self.system_ui = SystemView(
            self, 
            self._manual_inject, 
            self._save_session, 
            self._load_session,
            self._pause_all_workers,  # New
            self._close_all_workers   # New
        )
        
        right_col.addWidget(self.scroll, 3)
        right_col.addWidget(self.system_ui, 1)

        root_layout.addLayout(left_col, 4)
        root_layout.addLayout(right_col, 5)

    def _create_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QIcon.fromTheme("media-playback-start")) # System default play icon
        
        tray_menu = QMenu()
        restore_action = QAction("Open Interface", self)
        restore_action.triggered.connect(self.showNormal)
        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(self.close)
        
        tray_menu.addAction(restore_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)
        
        self.tray.setContextMenu(tray_menu)
        self.tray.show()
        
    def _watchdog_check(self):
        """Ensures background processes haven't crashed."""
        for aid, data in self.workers.items():
            if not data["is_paused"]:
                # poll() returns None if the process is still running
                if data["proc"].poll() is not None:
                    self.log_ui.log(f"CRASH DETECTED: Restarting {data['name']}...", "ERR")
                    worker_path = os.path.join("logic", "steam_worker.py")
                    data["proc"] = subprocess.Popen(
                        [sys.executable, worker_path, str(aid)],
                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                    )
        
    def _pause_all_workers(self):
        """Toggles pause for every active worker."""
        if not self.workers: return
        self.log_ui.log("EXECUTING GLOBAL PAUSE/RESUME", "WARN")
        for aid in list(self.workers.keys()):
            self._toggle_pause(aid)

    def _close_all_workers(self):
        """Terminates every worker and clears the UI list."""
        if not self.workers: return
        self.log_ui.log("TERMINATING ALL ACTIVE WORKERS", "ERR")
        
        # We use list() to avoid dictionary size change errors during loop
        for aid, data in list(self.workers.items()):
            self._kill_worker(aid, data["ui"])

    @Slot(int, str)
    def _spawn_worker(self, aid: int, name: str):
        if aid in self.workers:
            self.log_ui.log(f"SKIPPED: {name} is already active.", "WARN")
            return

        if len(self.workers) >= self.max_instances:
            self.log_ui.log(f"LIMIT REACHED: Max {self.max_instances} games.", "ERR")
            return

        # Initialize the Modular UI Component
        ui_card = WorkerModule(aid, name, self._kill_worker, self._toggle_pause)
        self.worker_layout.addWidget(ui_card)

        # Spawn Subprocess (Protects UI from DLL crashes)
        worker_path = os.path.join("logic", "steam_worker.py")
        proc = subprocess.Popen(
            [sys.executable, worker_path, str(aid)],
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )

        self.workers[aid] = {
            "proc": proc,
            "ui": ui_card,
            "start_ts": time.time(),
            "offset": 0.0,
            "is_paused": False,
            "name": name
        }
        self.log_ui.log(f"IDLING: {name}", "INFO")

    def _kill_worker(self, aid: int, widget: QWidget):
        if aid in self.workers:
            self.workers[aid]["proc"].terminate()
            del self.workers[aid]
            widget.deleteLater()
            self.log_ui.log(f"REMOVED: {aid}", "ERR")

    def _toggle_pause(self, aid: int):
        data = self.workers[aid]
        if not data["is_paused"]:
            # Capture elapsed time and kill process
            data["offset"] += (time.time() - data["start_ts"])
            data["proc"].terminate()
            data["is_paused"] = True
            self.log_ui.log(f"PAUSED: {data['name']}", "SYS")
        else:
            # Resume and start new process
            data["start_ts"] = time.time()
            worker_path = os.path.join("logic", "steam_worker.py")
            data["proc"] = subprocess.Popen([sys.executable, worker_path, str(aid)])
            data["is_paused"] = False
            self.log_ui.log(f"RESUMED: {data['name']}", "SYS")

    def _ui_sync_loop(self):
        """Global UI Heartbeat: Syncs timers and total uptime."""
        now = time.time()
        for aid, data in self.workers.items():
            total_sec = data["offset"]
            if not data["is_paused"]:
                total_sec += (now - data["start_ts"])
            
            # Format to HH:MM:SS
            time_str = str(timedelta(seconds=int(total_sec)))
            data["ui"].update_time(time_str, data["is_paused"])
        
        self.system_ui.update_total(self.workers)

    def _manual_inject(self, aid_str: str):
        if aid_str.isdigit():
            aid = int(aid_str)
            name = self.engine.lookup_map.get(aid, f"Manual Inject ({aid})")
            self._spawn_worker(aid, name)

    def _save_session(self):
        self.session.persist_session(self.workers)
        self.log_ui.log("SESSION PERSISTED", "INFO")

    def _load_session(self):
        data = self.session.restore_session()
        active_ids = data.get("active_ids", [])
        if not active_ids: return

        self.log_ui.log(f"RESTORING {len(active_ids)} GAMES...", "SYS")
        for aid in active_ids:
            name = self.engine.lookup_map.get(int(aid), f"AppID {aid}")
            self._spawn_worker(int(aid), name)

    def closeEvent(self, event):
        """Cleanup: Kills all subprocesses before exiting."""
        for aid in list(self.workers.keys()):
            self.workers[aid]["proc"].terminate()
        event.accept()

if __name__ == "__main__":
    # Support for High-DPI displays
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) # Allows tray to keep it alive
    
    window = OmnipotentIdler()
    window.show()
    sys.exit(app.exec())