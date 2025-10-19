from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QScrollArea, QMessageBox, QFileDialog,
                             QInputDialog, QLabel, QFrame, QTabWidget, QSlider,
                             QGroupBox)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt
from core.mod_manager import ModManager
from core.misc_manager import MiscManager
from core.web_manager import WebManager
from ui.mod_tile import ModTile
from pathlib import Path
import webbrowser

class MainWindow(QMainWindow):
    def __init__(self, config_manager):
        super().__init__()
        self.config = config_manager
        self.mod_manager = ModManager(config_manager)
        self.misc_manager = MiscManager(config_manager)
        self.web_manager = WebManager(config_manager)
        self.mod_tiles = {}
        
        self.setWindowTitle("Deadlock Mod Manager")
        self.setWindowIcon(QIcon("DeadLockLogo.ico"))
        self.setMinimumSize(800, 600)
        
        self.init_ui()
        config_manager.load_unloaded_mods(self)
        self.load_mods()

        if not self.config.get_is_patched():
            QMessageBox.information(
                self,
                "Warning",
                f"Your GameInfo.gi needs patching for mods to work! Use the patch GameInfo.gi button at the top of the next window"
            )

    def init_ui(self):
        """Initialize the user interface"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        self.tabs = QTabWidget()
        
        # Create tabs
        self.mods_tab = self.create_mods_tab()
        self.misc_tab = self.create_misc_tab()
        
        self.tabs.addTab(self.mods_tab, "Mods")
        self.tabs.addTab(self.misc_tab, "Misc")
        
        main_layout.addWidget(self.tabs)

    def create_mods_tab(self):
        """Create the mods management tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Top buttons
        button_layout = QHBoxLayout()
        
        self.add_mod_btn = QPushButton("Add Mod")
        self.add_mod_btn.clicked.connect(self.add_mod)
        
        self.patch_gameinfo_btn = QPushButton("Patch gameinfo.gi")
        self.patch_gameinfo_btn.clicked.connect(self.patch_gameinfo)
        
        self.restore_gameinfo_btn = QPushButton("Restore gameinfo.gi")
        self.restore_gameinfo_btn.clicked.connect(self.restore_gameinfo)
        
        button_layout.addWidget(self.add_mod_btn)
        button_layout.addWidget(self.patch_gameinfo_btn)
        button_layout.addWidget(self.restore_gameinfo_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        layout.addWidget(separator)
        
        # Scroll area for mods
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # Container for mod tiles
        self.mods_container = QWidget()
        self.mods_layout = QVBoxLayout(self.mods_container)
        self.mods_layout.setAlignment(Qt.AlignTop)
        
        scroll_area.setWidget(self.mods_container)
        layout.addWidget(scroll_area)
        
        return tab

    def create_misc_tab(self):
        """Create the misc settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setAlignment(Qt.AlignTop)
        
        # FOV Settings Group
        fov_group = QGroupBox("Field of View (FOV)")
        fov_layout = QVBoxLayout()
        FAKE_fov_layout = QVBoxLayout()
        
        # Description
        fov_desc = QLabel("Adjust the aspect ratio to change FOV (higher = zoomed out)")
        fov_desc.setStyleSheet("color: gray; font-size: 11px;")
        fov_layout.addWidget(fov_desc)
        FAKE_fov_layout.addWidget(fov_desc)
        
        # Slider with label
        slider_layout = QHBoxLayout()
        
        fov_label = QLabel("Aspect Ratio:")
        slider_layout.addWidget(fov_label)
        
        # Slider
        self.fov_slider = QSlider(Qt.Horizontal)
        self.fov_slider.setMinimum(40)
        self.fov_slider.setMaximum(160)
        self.fov_slider.setValue(90)
        self.fov_slider.setTickPosition(QSlider.TicksBelow)
        self.fov_slider.setTickInterval(5)
        self.fov_slider.valueChanged.connect(self.on_fov_changed)
        slider_layout.addWidget(self.fov_slider)
        
        self.fov_value_label = QLabel("90.0")
        self.fov_value_label.setStyleSheet("font-weight: bold; min-width: 40px;")
        slider_layout.addWidget(self.fov_value_label)
        
        fov_layout.addLayout(slider_layout)
        
        # Apply button
        apply_fov_btn = QPushButton("Apply FOV")
        apply_fov_btn.clicked.connect(self.apply_fov)
        fov_layout.addWidget(apply_fov_btn)

        fov_group.setLayout(fov_layout)
        layout.addWidget(fov_group)

        #--------------------------

        # FOV Settings Group
        FAKE_fov_group = QGroupBox("Fake Field of View (F-FOV)")
        #fov_layout = QVBoxLayout()
        FAKE_fov_layout = QVBoxLayout()
        
        # Description
        FAKE_fov_desc = QLabel("What this really does is change the aspect ratio which makes everything more zoomed out (Not very flexable but not as much warping as with real fov)")
        FAKE_fov_desc.setStyleSheet("color: gray; font-size: 11px;")
        FAKE_fov_layout.addWidget(FAKE_fov_desc)
        
        # Slider with label
        FAKE_slider_layout = QHBoxLayout()
        
        FAKE_fov_label = QLabel("Aspect Ratio:")
        FAKE_slider_layout.addWidget(FAKE_fov_label)
        
        # Slider: 1.0 to 4.0, steps of 0.1
        self.FAKE_fov_slider = QSlider(Qt.Horizontal)
        self.FAKE_fov_slider.setMinimum(10)  # 1.0
        self.FAKE_fov_slider.setMaximum(40)  # 4.0
        self.FAKE_fov_slider.setValue(20)    # 2.0 default
        self.FAKE_fov_slider.setTickPosition(QSlider.TicksBelow)
        self.FAKE_fov_slider.setTickInterval(5)
        self.FAKE_fov_slider.valueChanged.connect(self.on_fov_changed)
        FAKE_slider_layout.addWidget(self.FAKE_fov_slider)
        
        self.FAKE_fov_value_label = QLabel("2.0")
        self.FAKE_fov_value_label.setStyleSheet("font-weight: bold; min-width: 40px;")
        FAKE_slider_layout.addWidget(self.FAKE_fov_value_label)
        
        FAKE_fov_layout.addLayout(FAKE_slider_layout)

        apply_FAKE_fov_btn = QPushButton("Apply FAKE FOV")
        apply_FAKE_fov_btn.clicked.connect(self.apply_FAKE_fov)
        FAKE_fov_layout.addWidget(apply_FAKE_fov_btn)
        
        FAKE_fov_group.setLayout(FAKE_fov_layout)
        layout.addWidget(FAKE_fov_group)
        
        layout.addStretch()
        
        # Load current FOV value
        self.load_current_fov()
        self.load_current_FAKE_fov()
        
        return tab

    def on_fov_changed(self, value):
        """Update FOV label when slider moves"""
        fov_value = value
        self.fov_value_label.setText(f"{fov_value}")

    def on_FAKE_fov_changed(self, value):
        """Update fake FOV label when slider moves"""
        FAKE_fov_value = value / 10.0
        self.FAKE_fov_value_label.setText(f"{FAKE_fov_value:.1f}")

    def load_current_fov(self):
        """Try to load current FOV setting from gameinfo.gi"""
        try:
            ok, fov_value = self.misc_manager.load_current_fov()
            if ok:
                self.fov_slider.setValue(int(fov_value))
        except:
            pass

    def load_current_FAKE_fov(self):
        """Try to load current FAKE FOV setting from gameinfo.gi"""
        try:
            ok, FAKE_fov_value = self.misc_manager.load_current_FAKE_fov()
            if ok:
                self.FAKE_fov_slider.setValue(int(FAKE_fov_value * 10))
        except:
            pass

    def apply_fov(self):
        """Try to apply FOV changes to gameinfo.gi"""
        try:
            fov_value = self.fov_slider.value()
            applied = self.misc_manager.apply_fov(fov_value)
            if applied:
                QMessageBox.information(
                    self,
                    "Success",
                    f"FOV set to {fov_value:.1f}!\nRestart Deadlock for changes to take effect."
                )
            else:
                QMessageBox.information(
                    self,
                    "Warning",
                    f"Failed to set FOV due to an unknown error!"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to apply FOV: {str(e)}"
            )

    def apply_FAKE_fov(self):
        """Try to apply FAKE FOV changes to gameinfo.gi"""
        try:
            FAKE_fov_value = self.FAKE_fov_slider.value()/10.0
            applied = self.misc_manager.apply_FAKE_fov(FAKE_fov_value)
            if applied:
                QMessageBox.information(
                    self,
                    "Success",
                    f"fake FAKE FOV set to {FAKE_fov_value:.1f}!\nRestart Deadlock for changes to take effect."
                )
            else:
                QMessageBox.information(
                    self,
                    "Warning",
                    f"Failed to set fake FAKE FOV due to an unknown error!"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to apply fake FAKE FOV: {str(e)}"
            )
    
    def load_mods(self):
        """Load all mods from config and display them"""
        # Clear existing tiles
        for tile in self.mod_tiles.values():
            tile.deleteLater()
        self.mod_tiles.clear()
        
        # Load mods
        to_remove_mods = []
        mods = self.config.get_all_mods()
        for mod_name, mod_info in mods.items():
            # Make sure mods still exist
            for file in mod_info["files"]:
                if not Path(file).exists():
                    # Remove the file from the files list
                    mod_info["files"].remove(file)
                    self.config.save_config()
                    continue
            # If the files list is empty that means we cant find any of the files so most likely the mod has been removed
            if not mod_info["files"]:
                to_remove_mods.append(mod_name)
            else:
                self.add_mod_tile(mod_name, mod_info)
            
            # We remove mods in a second loop to avoid changing the mods list size while going over it
            for mod in to_remove_mods:
                self.config.remove_mod(mod_name)
    
    def add_mod_tile(self, mod_name, mod_info):
        """Add a mod tile to the UI"""
        tile = ModTile(mod_name, mod_info, self)
        tile.toggle_requested.connect(self.on_toggle_mod)
        tile.rename_requested.connect(self.on_rename_mod)
        tile.delete_requested.connect(self.on_delete_mod)
        tile.update_requested.connect(self.on_update_mod)
        
        self.mods_layout.addWidget(tile)
        self.mod_tiles[mod_name] = tile
    
    def add_mod(self):
        """Handle add mod button click"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Mod File",
            "",
            "Mod Files (*.zip *.rar *.7z *.vpk);;All Files (*.*)"
        )
        
        if not file_path:
            return
        
        # Ask for mod name
        from pathlib import Path
        default_name = Path(file_path).stem
        
        mod_name, ok = QInputDialog.getText(
            self,
            "Mod Name*",
            "Enter a name for this mod:",
            text=default_name
        )
        if not ok or not mod_name:
            return
        # mod_version, ok = QInputDialog.getText(
        #     self,
        #     "Mod Version (Skippable - leave blank)",
        #     "Enter a version \{Vx.x.x\} for this mod (if any):",
        #     text=self.config.extract_version(default_name)
        # )
        # if not ok:
        #     return
        mod_url, ok = QInputDialog.getText(
            self,
            "Mod Url (Skippable - leave blank)",
            "Enter a GameBanana link for this mod (if any):",
            text=""
        )
        if not ok:
            return
        
        try:
            # Never trust the user...
            #mod_version = self.config.extract_version(mod_version)
            # temp one untill we decide to try implement auto updates again
            mod_version = self.config.extract_version(default_name)
            # Add the mod
            final_name, pak_number = self.mod_manager.add_mod_from_file(file_path, mod_name,
                                                                         mod_version, mod_url)
            
            # Reload mods
            self.load_mods()
            
            QMessageBox.information(
                self,
                "Success",
                f"Mod '{final_name}' installed successfully as pak{pak_number}!"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to install mod: {str(e)}"
            )
    
    def patch_gameinfo(self):
        """Handle patch gameinfo button click"""
        try:
            success, message = self.mod_manager.patch_gameinfo()
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.warning(self, "Warning", message)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to patch gameinfo.gi: {str(e)}"
            )
    # TODO: lots of duplicated code here make a generic function
    def restore_gameinfo(self):
        """Handle restore gameinfo button click"""
        try:
            success, message = self.mod_manager.restore_gameinfo()
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.warning(self, "Warning", message)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to restore gameinfo.gi: {str(e)}"
            )
    
    def on_toggle_mod(self, mod_name, enabled):
        """Handle mod toggle"""
        try:
            mod_count = self.config.get_mods_count()
            self.mod_manager.toggle_mod(mod_name, enabled)

            # Update tile state
            if mod_name in self.mod_tiles:
                self.mod_tiles[mod_name].set_enabled(enabled)
        except Exception as e:
            # See if any was removed
            if mod_count != self.config.get_mods_count():
                self.load_mods()
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to toggle mod: {str(e)}"
            )
    
    def on_rename_mod(self, old_name):
        """Handle mod rename"""
        new_name, ok = QInputDialog.getText(
            self,
            "Rename Mod",
            "Enter new name:",
            text=old_name
        )
        
        if not ok or not new_name or new_name == old_name:
            return
        
        try:
            self.mod_manager.rename_mod(old_name, new_name)
            self.load_mods()
            
            QMessageBox.information(
                self,
                "Success",
                f"Mod renamed to '{new_name}'"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to rename mod: {str(e)}"
            )
    
    def on_delete_mod(self, mod_name):
        """Handle mod deletion"""
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete '{mod_name}'?\n\n"
            "This will permanently delete the mod files!",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.mod_manager.delete_mod(mod_name)
                self.load_mods()
                
                QMessageBox.information(
                    self,
                    "Success",
                    f"Mod '{mod_name}' deleted successfully"
                )
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Failed to delete mod: {str(e)}"
                )

    def on_update_mod(self, mod_name):
        """Handle mod updates"""
        mods = self.config.get_all_mods()
        if mod_name not in mods:
            raise ValueError(f"Mod '{mod_name}' not found!")
        mod_info = mods[mod_name]

        mod_url = mod_info["mod_url"]
        webbrowser.open(mod_url)
        # Put on hold
        # mod_version = mod_info["mod_version"]
        # ok, local_version, web_version = self.web_manager.check_for_update(mod_version, mod_url)
        # if ok:
        #     reply = QMessageBox.question(
        #         self,
        #         "Update found",
        #         f"Are you sure you want to update '{mod_name}'-'{local_version}' to '{web_version}'?",
        #         QMessageBox.Yes | QMessageBox.No,
        #         QMessageBox.No
        #     )
        # else:
        #     QMessageBox.information(
        #         self,
        #         "No Update found",
        #         f"You seem to be on the latest version: '{local_version}'"
        #     )
        #     return
        
        # if reply == QMessageBox.Yes:
        #     try:
        #         download_path = self.web_manager.download_mod(mod_url)
        #         new_mod_name = self.config.remove_version_from_name(mod_name) + web_version
        #         # Add the mod
        #         final_name, pak_number = self.mod_manager.add_mod_from_file(download_path, new_mod_name,
        #                                                                     web_version, mod_url)
        #         # Finnaly we remove the old version
        #         self.mod_manager.delete_mod(mod_name)
        #         # Reload mods
        #         self.load_mods()
                
        #         QMessageBox.information(
        #             self,
        #             "Success",
        #             f"Mod '{final_name}' installed successfully as pak{pak_number}!"
        #         )

        #     except Exception as e:
        #         QMessageBox.critical(
        #             self,
        #             "Error",
        #             f"Failed to delete mod: {str(e)}"
        #         )    
