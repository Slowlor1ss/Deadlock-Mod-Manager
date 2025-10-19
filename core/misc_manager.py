import shutil
import re
import zipfile
import rarfile
import py7zr
from pathlib import Path

# TODO: turn in to generic function(s)
class MiscManager:
    def __init__(self, config_manager):
        self.config = config_manager
        
    def apply_FAKE_fov(self, fov_value):
        """Apply FOV changes to gameinfo.gi"""
        gameinfo_path = self.config.get_gameinfo_path()
        
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        
        # Read the current file
        with open(gameinfo_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # make backup if applicable
        self.config.make_gameinfo_backup(content)
            
        # TODO: try "citadel_camera_fov" insead default 90
        # Check if convars section exists
        if 'ConVars' in content:
            # Check if r_aspectratio exists
            import re
            if re.search(r'"r_aspectratio"', content):
                # Replace existing value
                content = re.sub(
                    r'"r_aspectratio"\s+"[^"]+"',
                    f'"r_aspectratio" "{fov_value}"',
                    content
                )
            else:
                # Add to convars section
                content = re.sub(
                    r'(?s)(ConVars\s*\{)',
                    f'''\\1
        // MOD-START @deadlock mod manager: r_aspectratio is added by the deadlock mod manager to change FOV
        "r_aspectratio" "{fov_value}"
        // MOD-END @deadlock mod manager''',
                    content
                )
        else:
            return False
    
        # Write back
        with open(gameinfo_path, 'w') as f:
            f.write(content)
        
        return True

    def load_current_FAKE_fov(self):
        """Load current FOV setting from gameinfo.gi"""
        gameinfo_path = self.config.get_gameinfo_path() 
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        
        with open(gameinfo_path, 'r') as f:
            content = f.read()
        
        # Find r_aspectratio value
        import re
        match = re.search(r'"r_aspectratio"\s+"([^"]+)"', content)
        if match:
            current_value = float(match.group(1))
            return True, current_value
        else:
            return False, -1
        
    def apply_fov(self, fov_value):
        """Apply FOV changes to gameinfo.gi"""
        gameinfo_path = self.config.get_gameinfo_path()
        
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        
        # Read the current file
        with open(gameinfo_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # make backup if applicable
        self.config.make_gameinfo_backup(content)
            
        # TODO: try "citadel_camera_fov" insead default 90
        # Check if convars section exists
        if 'ConVars' in content:
            # Check if r_aspectratio exists
            import re
            if re.search(r'"citadel_camera_fov"', content):
                # Replace existing value
                content = re.sub(
                    r'"citadel_camera_fov"\s+"[^"]+"',
                    f'"citadel_camera_fov" "{fov_value}"',
                    content
                )
            else:
                # Add to convars section
                content = re.sub(
                    r'(?s)(ConVars\s*\{)',
                    f'''\\1
        // MOD-START @deadlock mod manager: citadel_camera_fov is added by the deadlock mod manager to change FOV
        "citadel_camera_fov" "{fov_value}"
        // MOD-END @deadlock mod manager''',
                    content
                )
        else:
            return False
    
        # Write back
        with open(gameinfo_path, 'w') as f:
            f.write(content)
        
        return True
    
    def load_current_fov(self):
        """Load current FOV setting from gameinfo.gi"""
        gameinfo_path = self.config.get_gameinfo_path() 
        if not gameinfo_path.exists():
            raise FileNotFoundError(f"gameinfo.gi not found at {gameinfo_path}")
        
        with open(gameinfo_path, 'r') as f:
            content = f.read()
        
        # Find r_aspectratio value
        import re
        match = re.search(r'"citadel_camera_fov"\s+"([^"]+)"', content)
        if match:
            current_value = float(match.group(1))
            return True, current_value
        else:
            return False, -1
