from PySide6.QtWidgets import QFrame, QVBoxLayout, QTextEdit, QLabel
from PySide6.QtGui import QFont, QTextCursor

class LogView(QFrame):
    def __init__(self, master):
        super().__init__(master)
        
        # M3 Surface Container styling
        self.setStyleSheet("""
            QFrame { 
                background-color: #0D0D0D; 
                border-radius: 24px; 
                border: 1px solid #1F1F1F; 
            }
            QTextEdit {
                background-color: #050505;
                color: #E6E1E5;
                border: none;
                border-radius: 12px;
                padding: 10px;
                font-family: 'JetBrains Mono';
                font-size: 11px;
            }
        """)

        layout = QVBoxLayout(self)
        
        self.header = QLabel("SYSTEM LOGS")
        self.header.setStyleSheet("color: #625F66; font-weight: bold; font-size: 10px; border: none;")
        layout.addWidget(self.header)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        layout.addWidget(self.log_box)

    def log(self, message: str, level: str = "SYS"):
        import time
        timestamp = time.strftime('%H:%M:%S')
        
        # Simple color coding via HTML for Qt
        colors = {"INFO": "#D0BCFF", "ERR": "#F2B8B5", "SYS": "#00FF41"}
        color = colors.get(level, "#938F99")
        
        log_entry = f'<span style="color: {color};">[{timestamp}] {level} ></span> {message}<br>'
        
        # High-performance append
        self.log_box.append(log_entry)
        self.log_box.moveCursor(QTextCursor.End)