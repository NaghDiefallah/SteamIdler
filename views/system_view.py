from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel
from PySide6.QtCore import Qt

class SystemView(QFrame):
    def __init__(self, master, inject_cb, save_cb, load_cb, pause_all_cb, close_all_cb):
        super().__init__(master)
        
        self.setStyleSheet("""
            QFrame { 
                background-color: #121212; 
                border-radius: 28px; 
                border: 1px solid #222222; 
            }
            QLineEdit {
                background-color: #1C1B1F;
                color: white;
                border: 1px solid #49454F;
                border-radius: 8px;
                padding: 8px;
            }
            QPushButton {
                background-color: #2B2B2B;
                color: #E6E1E5;
                border-radius: 10px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton#Primary { background-color: #1F538D; }
            QPushButton#Warning { background-color: #8D5F1F; color: white; }
            QPushButton#Danger { background-color: #8D1F1F; color: white; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # AppID Input Group
        self.m_inp = QLineEdit()
        self.m_inp.setPlaceholderText("ENTER STEAM APPID")
        layout.addWidget(self.m_inp)

        self.inject_btn = QPushButton("FORCE INJECT")
        self.inject_btn.setObjectName("Primary")
        self.inject_btn.clicked.connect(lambda: inject_cb(self.m_inp.text()))
        layout.addWidget(self.inject_btn)

        # Bulk Actions (New)
        bulk_row = QHBoxLayout()
        self.pause_all_btn = QPushButton("PAUSE ALL")
        self.pause_all_btn.setObjectName("Warning")
        self.pause_all_btn.clicked.connect(pause_all_cb)
        
        self.close_all_btn = QPushButton("CLOSE ALL")
        self.close_all_btn.setObjectName("Danger")
        self.close_all_btn.clicked.connect(close_all_cb)
        
        bulk_row.addWidget(self.pause_all_btn)
        bulk_row.addWidget(self.close_all_btn)
        layout.addLayout(bulk_row)

        # Session Actions
        btn_row = QHBoxLayout()
        self.save_btn = QPushButton("SAVE SESSION")
        self.save_btn.clicked.connect(save_cb)
        self.load_btn = QPushButton("LOAD SESSION")
        self.load_btn.clicked.connect(load_cb)
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.load_btn)
        layout.addLayout(btn_row)

        # Stats Card
        self.stats_area = QFrame()
        self.stats_area.setStyleSheet("background: #1C1B1F; border-radius: 15px; border: none;")
        stats_layout = QVBoxLayout(self.stats_area)
        self.total_lbl = QLabel("00:00:00")
        self.total_lbl.setAlignment(Qt.AlignCenter)
        self.total_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #00FF41; border: none;")
        sub_lbl = QLabel("TOTAL UPTIME")
        sub_lbl.setAlignment(Qt.AlignCenter)
        sub_lbl.setStyleSheet("color: #938F99; font-size: 10px; border: none;")
        stats_layout.addWidget(self.total_lbl)
        stats_layout.addWidget(sub_lbl)
        layout.addWidget(self.stats_area)

    def update_total(self, workers):
        import time
        from datetime import timedelta
        now = time.time()
        total_sec = sum(int(now - d["start_ts"]) for d in workers.values() if not d["is_paused"])
        total_sec += sum(int(d["offset"]) for d in workers.values())
        self.total_lbl.setText(str(timedelta(seconds=total_sec)))