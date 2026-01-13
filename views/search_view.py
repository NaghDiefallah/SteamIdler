from PySide6.QtWidgets import (QFrame, QVBoxLayout, QLineEdit, QScrollArea, 
                             QWidget, QLabel, QPushButton, QHBoxLayout)
from PySide6.QtCore import Qt, QTimer, Slot

class SearchView(QFrame):
    def __init__(self, master, engine, spawn_callback):
        super().__init__(master)
        self.engine = engine
        self.spawn_callback = spawn_callback
        self.row_pool = []  # Performance: Object Pooling
        
        # Debounce timer for sub-100ms response feel
        self._timer = QTimer()
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._run_search)

        self._apply_styles()
        self._init_ui()

    def _apply_styles(self):
        self.setStyleSheet("""
            QFrame#SearchContainer { 
                background-color: #0D0D0D; 
                border-radius: 24px; 
                border: 1px solid #1F1F1F; 
            }
            QLineEdit {
                background-color: #161616;
                color: #E6E1E5;
                border: 1px solid #2B2B2B;
                border-radius: 20px;
                padding: 10px 18px;
                font-size: 14px;
                font-weight: 500;
            }
            QLineEdit:focus { border: 1px solid #1F538D; }
        """)
        self.setObjectName("SearchContainer")

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(15)

        # M3 Search Bar
        self.inp = QLineEdit()
        self.inp.setPlaceholderText("Search 180,000+ Games...")
        self.inp.textChanged.connect(self._debounce)
        layout.addWidget(self.inp)

        # Results Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        
        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setAlignment(Qt.AlignTop)
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.setSpacing(6)
        
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

        # Pre-create 10 reusable rows (The Pool)
        for _ in range(10):
            row = self._create_row_widget()
            self.row_pool.append(row)
            self.container_layout.addWidget(row['frame'])
            row['frame'].hide()

    def _create_row_widget(self):
        """Creates a high-performance reusable list item."""
        f = QFrame()
        f.setFixedHeight(64)
        f.setStyleSheet("""
            QFrame { background: #141414; border-radius: 12px; border: none; }
            QFrame:hover { background: #1C1C1C; }
        """)
        
        l = QHBoxLayout(f)
        l.setContentsMargins(12, 0, 12, 0)

        # Text Stack: Name (Top) | ID (Bottom)
        text_stack = QVBoxLayout()
        text_stack.setSpacing(2)
        
        name_lbl = QLabel("GAME NAME")
        name_lbl.setStyleSheet("color: #E6E1E5; font-weight: bold; font-size: 13px; background: transparent;")
        
        id_lbl = QLabel("APPID: 0000")
        id_lbl.setStyleSheet("color: #938F99; font-family: 'JetBrains Mono'; font-size: 10px; background: transparent;")
        
        text_stack.addWidget(name_lbl)
        text_stack.addWidget(id_lbl)

        btn = QPushButton("+")
        btn.setFixedSize(32, 32)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton { 
                background: #1F538D; color: white; border-radius: 16px; 
                font-size: 18px; font-weight: bold; border: none;
            }
            QPushButton:hover { background: #2A6BBA; }
        """)

        l.addLayout(text_stack, 1)
        l.addWidget(btn)

        return {'frame': f, 'name': name_lbl, 'id': id_lbl, 'btn': btn}

    def _debounce(self):
        self._timer.start(120)

    @Slot()
    def _run_search(self):
        query = self.inp.text().strip()
        
        # Hide all pooled rows initially
        for row in self.row_pool:
            row['frame'].hide()

        if not query: return

        # Search Engine Call
        results = self.engine.search(query, limit=10)

        for i, res in enumerate(results):
            if i >= len(self.row_pool): break
            
            row = self.row_pool[i]
            # Update labels (faster than destroying/creating)
            row['name'].setText(res['name'].upper())
            row['id'].setText(f"STEAM APPID: {res['id']}")
            
            # Reconnect button safely
            try: row['btn'].clicked.disconnect()
            except: pass
            row['btn'].clicked.connect(lambda checked, r=res: self.spawn_callback(r['id'], r['name']))
            
            row['frame'].show()