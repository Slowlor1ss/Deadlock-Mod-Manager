import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow
from core.config_manager import ConfigManager

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Deadlock Mod Manager")
    
    # Initialize config manager
    config_manager = ConfigManager()
    
    # Check if game path is valid
    if not config_manager.validate_game_path():
        config_manager.prompt_game_path()

    # Create and show main window
    window = MainWindow(config_manager)
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()