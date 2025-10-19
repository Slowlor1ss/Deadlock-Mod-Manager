from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QLabel, QPushButton, 
                             QFrame, QMenu)
from PyQt5.QtCore import Qt, pyqtSignal

class ModTile(QFrame):
    toggle_requested = pyqtSignal(str, bool)  # mod_name, enabled
    rename_requested = pyqtSignal(str)  # mod_name
    delete_requested = pyqtSignal(str)  # mod_name
    update_requested = pyqtSignal(str)  # mod_name
    
    def __init__(self, mod_name, mod_info, parent=None):
        super().__init__(parent)
        self.mod_name = mod_name
        self.mod_info = mod_info
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the tile UI"""
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Mod name label
        self.name_label = QLabel(self.mod_name)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        
        # Pak number label
        pak_number = self.mod_info.get("pak_number", 0)
        #self.pak_label = QLabel(f"(pak{pak_number:02d})")
        self.pak_label = QLabel(f"(pak{pak_number})")
        self.pak_label.setStyleSheet("color: gray;")
        
        # Toggle button
        self.toggle_btn = QPushButton()
        self.toggle_btn.setFixedWidth(100)
        self.toggle_btn.clicked.connect(self.on_toggle_clicked)
        
        # Set initial state
        enabled = self.mod_info.get("enabled", True)
        self.set_enabled(enabled)
        
        # Add widgets to layout
        layout.addWidget(self.name_label)
        layout.addWidget(self.pak_label)
        layout.addStretch()
        layout.addWidget(self.toggle_btn)
        
        # Style the tile
        self.setFrameStyle(QFrame.Box | QFrame.Raised)
        self.setLineWidth(1)
        self.setStyleSheet("""
            ModTile {
                background-color: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 5px;
            }
            ModTile:hover {
                background-color: #e8e8e8;
            }
        """)
        
        # Enable right-click context menu
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def set_enabled(self, enabled):
        """Update the tile's enabled state"""
        self.mod_info["enabled"] = enabled
        
        if enabled:
            self.toggle_btn.setText("Enabled")
            self.toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
        else:
            self.toggle_btn.setText("Disabled")
            self.toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #da190b;
                }
            """)
    
    def on_toggle_clicked(self):
        """Handle toggle button click"""
        new_state = not self.mod_info["enabled"]
        self.toggle_requested.emit(self.mod_name, new_state)
    
    def show_context_menu(self, position):
        """Show right-click context menu"""
        menu = QMenu(self)
        
        rename_action = menu.addAction("Rename")
        delete_action = menu.addAction("Delete")
        
        delete_action.setStyleSheet("color: red;")
        
        action = menu.exec_(self.mapToGlobal(position))
        
        if action == rename_action:
            self.rename_requested.emit(self.mod_name)
        elif action == delete_action:
            self.delete_requested.emit(self.mod_name)

    def show_context_menu(self, position):
        """Show right-click context menu"""
        menu = QMenu(self)

        # Create actions
        rename_action = menu.addAction("Rename")
        delete_action = menu.addAction("Delete")
        update_action = menu.addAction("Check for updates")

        action = menu.exec_(self.mapToGlobal(position))

        # Handle the selection of actions
        if action == rename_action:
            self.rename_requested.emit(self.mod_name)
        elif action == delete_action:
            self.delete_requested.emit(self.mod_name)
        elif action == update_action:
            self.update_requested.emit(self.mod_name)