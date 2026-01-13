from PySide6.QtWidgets import QFrame, QLabel, QHBoxLayout, QPushButton, QVBoxLayout
from PySide6.QtCore import Qt

class WorkerModule(QFrame):
    def __init__(self, appid, name, kill_callback, pause_callback):
        super().__init__()
        self.appid = appid
        
        # M3 Elevated Card Styling
        # We use a distinct background and heavy rounding for the "Elevated" look
        self.setObjectName("WorkerCard")
        self.setFixedHeight(72)
        self.setStyleSheet("""
            QFrame#WorkerCard {
                background-color: #161616;
                border-radius: 16px;
                border: 1px solid #222;
            }
            QFrame#WorkerCard[state="paused"] {
                background-color: #0A0A0A;
                border: 1px solid #442222;
            }
        """)

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(16, 0, 16, 0)

        # 1. Info Block (M3 Headline Small)
        info_container = QVBoxLayout()
        info_container.setSpacing(0)
        
        self.name_label = QLabel(name.upper()[:28])
        self.name_label.setStyleSheet("font-weight: bold; color: #E6E1E5; font-size: 13px;")
        
        self.id_label = QLabel(f"APPID: {appid}")
        self.id_label.setStyleSheet("color: #938F99; font-family: 'JetBrains Mono'; font-size: 10px;")
        
        info_container.addWidget(self.name_label)
        info_container.addWidget(self.id_label)
        self.main_layout.addLayout(info_container, 1)

        # 2. High-Visibility Timer (M3 Display Small)
        self.timer_label = QLabel("00:00:00")
        self.timer_label.setStyleSheet("""
            font-family: 'JetBrains Mono'; 
            font-size: 20px; 
            font-weight: 800; 
            color: #00FF41;
        """)
        self.main_layout.addWidget(self.timer_label)

        # 3. Control Group (M3 Icon Buttons)
        self.controls = QHBoxLayout()
        self.controls.setSpacing(8)

        self.pause_btn = QPushButton("ll") # Pause Symbol
        self.pause_btn.setFixedSize(36, 36)
        self.pause_btn.setCursor(Qt.PointingHandCursor)
        self.pause_btn.setStyleSheet("""
            QPushButton { 
                background-color: #2B2B2B; color: white; border-radius: 18px; font-weight: bold; 
            }
            QPushButton:hover { background-color: #3D3D3D; }
        """)
        self.pause_btn.clicked.connect(lambda: pause_callback(self.appid))

        self.kill_btn = QPushButton("✕")
        self.kill_btn.setFixedSize(36, 36)
        self.kill_btn.setCursor(Qt.PointingHandCursor)
        self.kill_btn.setStyleSheet("""
            QPushButton { 
                background-color: #330000; color: #FF4B4B; border-radius: 18px; font-weight: bold; 
            }
            QPushButton:hover { background-color: #550000; }
        """)
        self.kill_btn.clicked.connect(lambda: kill_callback(self.appid, self))

        self.controls.addWidget(self.pause_btn)
        self.controls.addWidget(self.kill_btn)
        self.main_layout.addLayout(self.controls)

    def update_time(self, new_time, is_paused=False):
        """Updates the timer display and toggles card state visually."""
        self.timer_label.setText(new_time)
        
        # Dynamic Styling using Qt Properties
        state = "paused" if is_paused else "active"
        if self.property("state") != state:
            self.setProperty("state", state)
            self.style().unpolish(self)
            self.style().polish(self)
            
            # Update colors based on state
            timer_color = "#666" if is_paused else "#00FF41"
            self.timer_label.setStyleSheet(f"font-family: 'JetBrains Mono'; font-size: 20px; font-weight: 800; color: {timer_color};")
            self.pause_btn.setText("▶" if is_paused else "ll")