# Deadlock Mod Manager

A clean, modular mod manager for Deadlock with a PyQt5 GUI.
Project Structure

deadlock_mod_manager/
    main.py                 # Application entry point
    requirements.txt        # Python dependencies
    core/
        __init__.py
        config_manager.py   # Configuration and data management
         mod_manager.py     # Mod installation and management logic
    ui/
        __init__.py
        main_window.py      # Main application window
        mod_tile.py         # Individual mod tile widget

## Features
    Auto-detection: Automatically finds Deadlock installation
    Easy Installation: Supports .zip, .rar, .7z, and .vpk files
    Mod Management: Enable/disable, rename, delete, and update mods
    gameinfo.gi Patching: One-click patching after game updates
    Clean UI: Simple, intuitive interface with mod tiles
    Right-click Context Menu: Quick access to rename, delete, and find updates

## Installation
    Install .exe
        Just install the exe and run it it's that simple...

    Run Python tool yourself:
        Install Python 3.8 or higher
        Install dependencies:
            pip install -r requirements.txt
        Run the application:
            python main.py

## Usage
    First Launch
        The app will try to auto-detect your Deadlock installation and any existing mods
        If not found, you'll be prompted to select the folder manually

    Adding Mods
        Click "Add Mod"
        Select a mod file (.zip, .rar, .7z, or .vpk)
        Enter a name for the mod (optionally also add a link to the page you go it from)
        The mod will be installed and appear in the list

    Managing Mods
        Toggle: Click the Enabled/Disabled button to toggle mod state
        Rename: Right-click a mod tile and select "Rename"
        Delete: Right-click a mod tile and select "Delete" (permanent!)

Patching gameinfo.gi
    Click "Patch gameinfo.gi" to enable mod loading
    This needs to be done after each game update

## How It Works
    Mod Installation
        Extracts archives or uses .vpk files directly
        Assigns the next available pak number (pak01, pak02, etc.)
        Copies files to /game/citadel/addons/
        Saves mod information to config

## Configuration
    Config stored in ~/.deadlock_mod_manager/config.json
    Tracks game path, installed mods, and their states

## TODO
    Link tool to a mod website e.g. GameBanana
    Add drag-and-drop mod installation
    Add mod load order management
    Add mod conflict detection
    Add backup/restore functionality

    Allow reordering as deadlock read in order of pack number

    https://gamebanana.com/mods/625053 add some of these settings to misc,
    also add these to misc https://discord.com/channels/1231286446472691825/1278366347910316112

    Fix rar file format not working