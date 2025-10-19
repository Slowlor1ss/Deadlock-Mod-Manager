import json
import os
import re
import shutil
import string
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QInputDialog

class ConfigManager:
    def __init__(self):
        self.config_file = Path.home() / ".deadlock_mod_manager" / "config.json"
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {
            "game_path": None,
            "mods": {}, # mod_name: {pak_number: int, files: [list], enabled: bool, 
                        #            mod_version: float: string, mod_url: string }
            "was_patched": False
        }
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, indent=4, fp=f)
    
    def get_game_path(self):
        """Get the stored game path"""
        return self.config.get("game_path")
    
    def set_game_path(self, path):
        """Set and save the game path"""
        self.config["game_path"] = str(path)
        self.save_config()

    def get_is_patched(self):
        """Get weather gameinfo.gi in currently patched"""
        gameinfo_path = self.get_gameinfo_path()
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        with open(gameinfo_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return 'citadel/addons' in content

    def get_was_patched(self):
        """Get weather we patched gameinfor.gi in the past"""
        return self.config.get("was_patched")
    
    def set_was_patched(self, is_patched):
        """Set weather we patched gameinfor.gi in the past"""
        self.config["was_patched"] = str(is_patched)
        self.save_config()
    
    def validate_game_path(self):
        """Check if the stored game path exists and is valid"""
        game_path = self.get_game_path()
        if not game_path:
            # Try to find it automatically
            found_path = self.find_game_path()
            if found_path:
                self.set_game_path(found_path)
                return True
            return False
        
        path = Path(game_path)
        gameinfo_path = path / "game" / "citadel" / "gameinfo.gi"
        
        return path.exists() and gameinfo_path.exists()
    
    def find_game_path(self):
        """Try to auto-detect the game installation on all available drives and home directories"""
        
        # Get a list of all available drive letters (C, D, E, ...)
        drives = [f"{drive}:\\" for drive in string.ascii_uppercase if Path(f"{drive}:\\").exists()]
        
        # List of possible subdirectories within each drive
        possible_subdirs = [
            "Program Files (x86)/Steam/steamapps/common/Deadlock",
            "Program Files/Steam/steamapps/common/Deadlock",
            "Steam/steamapps/common/Deadlock"
        ]
        
        # Check drives first
        for drive in drives:
            for subdir in possible_subdirs:
                path = Path(drive) / subdir
                if path.exists() and (path / "game" / "citadel" / "gameinfo.gi").exists():
                    return path

        # This vexxes me lets check the home directory for Linux/macOS specific paths
        home = Path.home()
        possible_home_subdirs = [
            home / ".local" / "share" / "Steam" / "steamapps" / "common" / "Deadlock",
            home / "Library" / "Application Support" / "Steam" / "steamapps" / "common" / "Deadlock"
        ]
        
        for path in possible_home_subdirs:
            if path.exists() and (path / "game" / "citadel" / "gameinfo.gi").exists():
                return path

        return None
    
    def prompt_game_path(self):
        """Show dialog to select game path"""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setText("Deadlock installation not found!")
        msg.setInformativeText(
            "Please locate your Deadlock installation folder.\n\n"
            "To find it:\n"
            "1. Open Steam\n"
            "2. Right-click Deadlock\n"
            "3. Select 'Manage' -> 'Browse local files'\n"
            "4. Copy the path and select it in the next dialog"
        )
        msg.setWindowTitle("Setup Required")
        msg.exec_()
        
        path = QFileDialog.getExistingDirectory(
            None,
            "Select Deadlock Installation Folder",
            str(Path.home())
        )
        
        if path:
            self.set_game_path(path)
            return True
        return False
    
    def get_addons_path(self):
        """Get the addons folder path"""
        game_path = Path(self.get_game_path())
        return game_path / "game" / "citadel" / "addons"
    
    def get_gameinfo_path(self):
        """Get the gameinfo.gi file path"""
        game_path = Path(self.get_game_path())
        return game_path / "game" / "citadel" / "gameinfo.gi"
    
    def make_gameinfo_backup(self, content=None):
        "Makes a backup of gameinfo.gi if applicable"
        gameinfo_path = self.get_gameinfo_path()
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")

        # Check if not already patched and no backup exists in which case we want to make a backup
        # if the gameinfo.gi was patched but isnt anymore that means the game updated and we need to update our backup
        backup_path = gameinfo_path.with_suffix('.gi.backup')
        if 'citadel/addons' not in content and (not backup_path.exists() or self.get_was_patched()):
            # Create the backup file by copying the original gameinfo.gi to gameinfo.gi.backup
            backup_path = gameinfo_path.with_suffix('.gi.backup')

            # Overwrite the backup if it already exists
            shutil.copy(gameinfo_path, backup_path)
    
    def add_mod(self, mod_name, pak_number, files, enabled=True, version="0.0", url=""):
        """Add a mod to the config"""
        self.config["mods"][mod_name] = {
            "pak_number": pak_number,
            "files": files,
            "enabled": enabled,
            "mod_version": version,
            "mod_url": url
        }
        self.save_config()
    
    def move_mod(self, mod_name, new_paths):
        """Change path towards the mod in the config"""
        if mod_name in self.config["mods"]:
            self.config["mods"][mod_name]["files"] = new_paths
            self.save_config()

    def remove_mod(self, mod_name):
        """Remove a mod from the config"""
        if mod_name in self.config["mods"]:
            del self.config["mods"][mod_name]
            self.save_config()
    
    def rename_mod(self, old_name, new_name):
        """Rename a mod in the config, ensuring the new name doesn't already exist."""
        if old_name not in self.config["mods"]:
            raise KeyError(f"Mod '{old_name}' not found in the configuration!")
        if new_name in self.config["mods"]:
            raise ValueError(f"A mod with the name '{new_name}' already exists!")

        # Rename the mod if no conflicts
        self.config["mods"][new_name] = self.config["mods"].pop(old_name)
        self.save_config()
        print(f"Mod '{old_name}' renamed to '{new_name}' successfully!")
    
    def toggle_mod(self, mod_name, enabled):
        """Toggle mod enabled state"""
        if mod_name in self.config["mods"]:
            self.config["mods"][mod_name]["enabled"] = enabled
            self.save_config()
    
    def get_all_mods(self):
        """Get all mods"""
        return self.config.get("mods", {})
    
    def get_mods_count(self):
        """Get the amount of mods"""
        return len(self.config["mods"])
    
    # def get_next_pak_number(self):
    #     """Get the next available pak number"""
    #     mods = self.get_all_mods()
    #     if not mods:
    #         return 1
        
    #     used_numbers = [mod["pak_number"] for mod in mods.values()]
    #     return max(used_numbers) + 1
    def get_next_pak_number(self):
        """Get the next available pak number, always as a two-digit string"""
        mods = self.get_all_mods()
        
        if not mods:
            return "01"  # Return "01" as the first available pak number
        
        # Get the used pak numbers from the mods and convert them to integers
        used_numbers = [int(mod["pak_number"]) for mod in mods.values()]
        
        # Get the next pak number (the maximum used pak number + 1)
        next_number = max(used_numbers) + 1 if used_numbers else 1
        
        # Format the number as a two-digit string (e.g., 01, 02, ..., 99)
        return f"{next_number:02d}"

    def load_unloaded_mods(self, mainWindow):
        """Gets all mods that havent been loaded tough the manager"""
        # Get the path to the addons folder
        addons_path = self.get_addons_path()
        
        # Get a list of all .vpk files in the addons folder
        enabled_vpk_files = [file for file in addons_path.glob("*.vpk")]
        disabled_path = addons_path/"disabled"
        disabled_vpk_files = [file for file in disabled_path.glob("*.vpk")]
        
        # Get the list of loaded mod filenames
        loaded_files = set()
        for mod in self.config["mods"].values():
            loaded_files.update(mod["files"])
        
        # Function to process each mod file and handle both enabled and disabled
        def process_mod(vpk_file, is_enabled):
            mod_name = vpk_file.stem  # Use the filename without extension as the mod name
            
            # If the mod is already loaded, skip it
            if str(vpk_file) in loaded_files:
                return

            # If the mod isn't loaded, we'll add it
            pak_number = self.get_next_pak_number()  # Get the next available pak number
            
            dlg = QInputDialog(mainWindow)                 
            dlg.setInputMode( QInputDialog.TextInput) 
            dlg.setWindowTitle("Unnamed Mod('s) Found!")
            dlg.setLabelText(f"Enter a name for this mod: {mod_name}")   
            dlg.setTextValue(f"Unnamed{pak_number}")
            dlg.setWhatsThis("Some mods that were already in the addons folder were found, we like to name them so we can keep track of what mod is what, you can name them anything you like or if you dont know, you can just click \"ok\"")                   
            dlg.setCancelButtonText("Skip")
            dlg.resize(300,100)                             
            ok = dlg.exec_()                                
            mod_name = dlg.textValue()
            
            if not ok or not mod_name:
                return
            
            # Quick and simple thing to avoid duplicate names, 
            # it doesnt fully match with our behaviour in def rename_mod
            # but thats intentional as we want to keep everything short here as its the users first impression
            # they can always easily rename it later.
            original_mod_name = mod_name
            counter = 1
            while mod_name in self.config["mods"]:
                mod_name = f"{original_mod_name}{counter}"
                counter += 1

            # Rename the .vpk file to have the new pak number
            new_vpk_file = vpk_file.parent / f"pak{pak_number}_dir.vpk"
            vpk_file.rename(new_vpk_file)
            vpk_file = new_vpk_file # Update name
            
            files = [str(vpk_file)]  # Files will just contain the .vpk file path for now

            # Also, add this mod with a default name if it's not loaded
            # For now we dont bother asking here for a versiona and url as realisticly the user doesnt have it
            self.add_mod(mod_name, pak_number, files, is_enabled)
        
        for vpk_file in enabled_vpk_files:
            process_mod(vpk_file, True)

        for vpk_file in disabled_vpk_files:
            process_mod(vpk_file, False)
    
    def extract_version(self, mod_name):
        '''Get the version in vX.X.X format'''
        # Flexible regex pattern for multiple versioning formats
        version_pattern = r'v(\d+)[_.](\d+)(?:[_.](\d+))?|v(\d+)(?:[_.](\d+))?'
        
        # Search for the version pattern in the mod name
        match = re.search(version_pattern, mod_name)
        
        if match:
            # If it's in the form of vX_Y_Z or vX.Y etc.
            if match.group(1):  
                major = match.group(1)
                minor = match.group(2)
                patch = match.group(3) if match.group(3) else '0'  # Default patch to '0' if not found
            else:
                # It's in the form of vX (like deadweightweaponv21.zip or mod_v21)
                major = match.group(4)
                minor = match.group(5) if match.group(5) else '0'
                patch = '0'

            # Return the version in the format vX.Y.Z (default missing parts to 0)
            return f"v{major}.{minor}.{patch}"
        
        return None  # Return None if no version is found

    def remove_version_from_name(self, mod_name):
        '''Remove the version part from the mod name'''
        # Define a pattern that matches the version (vX.X.X or vX.X)
        version_pattern = r'(v(\d+)[_.](\d+)(?:[_.](\d+))?)|(v(\d+)(?:[_.](\d+))?)'
        
        # Search for the version part in the mod name
        match = re.search(version_pattern, mod_name)
        
        if match:
            # Remove the version part
            mod_name_without_version = re.sub(version_pattern, '', mod_name).strip('_-.')  # Remove version
            return mod_name_without_version
        else:
            return mod_name  # If no version is found, return the name as is