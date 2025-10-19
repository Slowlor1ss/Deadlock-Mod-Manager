import shutil
import re
import zipfile
import rarfile
import py7zr
from pathlib import Path

class ModManager:
    def __init__(self, config_manager):
        self.config = config_manager
    
    def ensure_addons_folder(self):
        """Create addons folder if it doesn't exist"""
        addons_path = self.config.get_addons_path()
        addons_path.mkdir(parents=True, exist_ok=True)
        return addons_path
    
    def patch_gameinfo(self):
        """Patch the gameinfo.gi file to read addons"""
        gameinfo_path = self.config.get_gameinfo_path()
        
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        
        # Read the current file
        with open(gameinfo_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if already patched
        if 'citadel/addons' in content:
            return True, "gameinfo.gi is already patched!"
        
        # make backup if applicable
        self.config.make_gameinfo_backup(content)
        
        # Find and replace SearchPaths section
        # Multiline regex to find the SearchPaths block (Just in case vavle ever desides to change the format) 
        # TODO: If they ever decide to have another token named searchpaths this might break so we should improve this by also checking if the parent is FileSystem
        search_paths_pattern = r'(?s)(SearchPaths\s*\{)'  # (?s) makes dot match newlines, .*? is non-greedy match
        # target = 'SearchPaths\n\t\t{'
        replacement = '''SearchPaths
        {
            // MOD-START @deadlock mod manager: These are paths added by the deadlock mod manager
            Game				citadel/addons
            Mod				    citadel
            Write				citadel      
            Write				core
            Mod				    core
            // MOD-END @deadlock mod manager
            '''
        
        # Search for the pattern and replace it
        if re.search(search_paths_pattern, content):
            content = re.sub(search_paths_pattern, replacement, content, count=1)
            
            # Write back the patched content
            with open(gameinfo_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.config.set_was_patched(True)
            return True, "gameinfo.gi patched successfully!"
        else:
            return False, "Could not find SearchPaths section in gameinfo.gi"
        
    def restore_gameinfo(self):
        """Restore the original gameinfo.gi from the backup"""
        gameinfo_path = self.config.get_gameinfo_path()
        backup_path = gameinfo_path.with_suffix('.gi.backup')
        
        # Check if the backup exists
        if not backup_path.exists():
            return False, f"Backup file {backup_path} not found."
        
        # Restore the backup by copying it over the original gameinfo.gi
        shutil.copy(backup_path, gameinfo_path)
        
        self.config.set_was_patched(False)
        return True, "gameinfo.gi restored successfully!"

    
    def extract_archive(self, archive_path, extract_to):
        """Extract zip, rar, or 7z archive"""
        archive_path = Path(archive_path)
        suffix = archive_path.suffix.lower()
        
        if suffix == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
        elif suffix == '.rar':
            with rarfile.RarFile(archive_path, 'r') as rar_ref:
                rar_ref.extractall(extract_to)
        elif suffix == '.7z':
            with py7zr.SevenZipFile(archive_path, 'r') as sz_ref:
                sz_ref.extractall(extract_to)
        else:
            raise ValueError(f"Unsupported archive format: {suffix}")
    
    def find_vpk_files(self, directory):
        """Recursively find all .vpk files in a directory"""
        vpk_files = []
        for file_path in Path(directory).rglob("*.vpk"):
            vpk_files.append(file_path)
        return vpk_files
    
    def add_mod_from_file(self, file_path, mod_name=None, mod_version="", mod_url=""):
        """Add a mod from a file (archive or vpk)"""
        file_path = Path(file_path)
        
        # Use filename as default mod name
        if not mod_name:
            mod_name = file_path.stem
        
        # Ensure addons folder exists
        addons_path = self.ensure_addons_folder()
        
        # Get next pak number
        pak_number = self.config.get_next_pak_number()
        
        vpk_files = []
        
        # Handle different file types
        if file_path.suffix.lower() == '.vpk':
            # Direct VPK file
            vpk_files = [file_path]
        else:
            # Archive file - extract it
            temp_extract = Path.home() / ".deadlock_mod_manager" / "temp" / mod_name
            temp_extract.mkdir(parents=True, exist_ok=True)
            
            try:
                self.extract_archive(file_path, temp_extract)
                vpk_files = self.find_vpk_files(temp_extract)
            except Exception as e:
                shutil.rmtree(temp_extract, ignore_errors=True)
                raise e
        
        if not vpk_files:
            raise ValueError("No .vpk files found in the archive!")
        
        # Copy VPK files to addons folder with proper naming
        installed_files = []
        for vpk_file in vpk_files:
            # Name it pak{number}_dir.vpk or pak{number}.vpk
            if '_dir' in vpk_file.name.lower():
                new_name = f"pak{pak_number}_dir.vpk"
            else:
                new_name = f"pak{pak_number}.vpk"
            
            dest_path = addons_path / new_name
            shutil.copy2(vpk_file, dest_path)
            installed_files.append(str(dest_path))
        
        # Clean up temp folder if we extracted
        if file_path.suffix.lower() != '.vpk':
            shutil.rmtree(temp_extract.parent, ignore_errors=True)
        
        # Save to config
        self.config.add_mod(mod_name, pak_number, installed_files, True, mod_version, mod_url)
        
        return mod_name, pak_number

    def toggle_mod(self, mod_name, enabled):
        """Enable or disable a mod by moving its files to/from a 'disabled' folder"""
        mods = self.config.get_all_mods()
        
        if mod_name not in mods:
            raise ValueError(f"Mod '{mod_name}' not found!")
        
        mod_info = mods[mod_name]
        
        # Make sure the file actually still exists
        mod_file_path = Path(mod_info["files"][0])
        if not Path(mod_info["files"][0]).exists():
            self.config.remove_mod(mod_name)
            raise FileNotFoundError(f"Cannot find {mod_name}, was it deleted?")
        
        # Get the directory where the mod files are stored
        mod_dir = mod_file_path.parent
        
        if mod_dir.name != "disabled":
            disabled_dir = mod_dir / "disabled"  # Folder where we store disabled mods
        else:
            disabled_dir = mod_dir

        # Ensure the 'disabled' folder exists
        if not disabled_dir.exists():
            disabled_dir.mkdir(parents=True, exist_ok=True)
        
        destinations = []
        # Move the mod's files based on the 'enabled' state
        for file_path in mod_info["files"]:
            file_path = Path(file_path)
            
            # Adjust file path based on the enabled/disabled state
            if not enabled:
                # If we disable the mod, the file should currently be in the addons folder
                source_file = disabled_dir.parent / file_path.name
            else:
                # If we enable the mod, the file should currently be in the disabled folder
                source_file = disabled_dir / file_path.name

            if source_file.exists():
                if enabled:
                    # Move the file back to the original location (one level above 'disabled' folder)
                    destination = disabled_dir.parent / file_path.name  # Move it back to the original folder
                    shutil.move(str(source_file), str(destination))  # Move the file
                    destinations.append(str(destination))
                else:
                    # Move the file to the 'disabled' folder
                    destination = disabled_dir / file_path.name  # Move it to the 'disabled' folder
                    shutil.move(str(source_file), str(destination))  # Move the file
                    destinations.append(str(destination))

        
        self.config.move_mod(mod_name, destinations)
        # Update the mod's enabled state in the config
        self.config.toggle_mod(mod_name, enabled)
    
    def delete_mod(self, mod_name):
        """Permanently delete a mod"""
        mods = self.config.get_all_mods()
        
        if mod_name not in mods:
            raise ValueError(f"Mod '{mod_name}' not found!")
        
        mod_info = mods[mod_name]
        
        # Delete all files
        for file_path in mod_info["files"]:
            file_path = Path(file_path)
            if file_path.exists():
                file_path.unlink()
        
        # Remove from config
        self.config.remove_mod(mod_name)
    
    def rename_mod(self, old_name, new_name):
        """Rename a mod"""
        self.config.rename_mod(old_name, new_name)