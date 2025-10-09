"""
Triple-Start Thread Generator Add-In for Fusion 360

Automates creation of segmented triple-start threads optimized for 3D printing.

Features:
- Face-based selection for male/female thread pairs
- Multiple thread profiles (V-thread, Buttress, Rounded)
- Automatic tolerance calculation
- Segmented thread geometry (60° segments typical)
- Lead-in chamfers for easy engagement
- Alignment stops for tactile "click" engagement
- Optimized for FDM 3D printing

Author: Fusion360_Threads Project
Version: 1.0.0
License: MIT
"""

import adsk.core
import adsk.fusion
import traceback
import sys
import os

# Add lib directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'commands'))

from commands.CreateThreadCommand import (
    CreateThreadCommandCreatedHandler,
    CMD_ID,
    CMD_NAME,
    CMD_DESCRIPTION
)

# Global variables
_app = adsk.core.Application.get()
_ui = _app.userInterface
_handlers = []
_command_def = None


def run(context):
    """
    Called when the add-in is loaded.
    
    Args:
        context: Dictionary with add-in metadata
    """
    try:
        global _command_def
        
        # Get the command definitions
        cmd_defs = _ui.commandDefinitions
        
        # Create command definition if it doesn't exist
        _command_def = cmd_defs.itemById(CMD_ID)
        if not _command_def:
            _command_def = cmd_defs.addButtonDefinition(
                CMD_ID,
                CMD_NAME,
                CMD_DESCRIPTION,
                './resources'  # Icon folder (relative to add-in root)
            )
        
        # Register command created event
        on_command_created = CreateThreadCommandCreatedHandler()
        _command_def.commandCreated.add(on_command_created)
        _handlers.append(on_command_created)
        
        # Add command to UI
        create_ui()
        
        # Notify user that add-in is loaded
        _ui.messageBox(
            'Triple-Start Thread Generator loaded successfully.\n\n'
            'Find it in: CREATE > Thread dropdown menu',
            'Add-In Loaded'
        )
        
    except:
        if _ui:
            _ui.messageBox('Failed to load add-in:\n{}'.format(traceback.format_exc()))


def stop(context):
    """
    Called when the add-in is stopped/unloaded.
    
    Args:
        context: Dictionary with add-in metadata
    """
    try:
        # Remove UI elements
        remove_ui()
        
        # Delete command definition
        if _command_def:
            _command_def.deleteMe()
        
        # Clear handlers
        _handlers.clear()
        
    except:
        if _ui:
            _ui.messageBox('Failed to stop add-in:\n{}'.format(traceback.format_exc()))


def create_ui():
    """Create UI elements for the add-in."""
    try:
        # Get the CREATE workspace
        workspaces = _ui.workspaces
        create_workspace = workspaces.itemById('FusionSolidEnvironment')
        
        if not create_workspace:
            _ui.messageBox('Could not find CREATE workspace')
            return
        
        # Get the SOLID tab
        toolbar_tabs = create_workspace.toolbarTabs
        solid_tab = toolbar_tabs.itemById('SolidTab')
        
        if not solid_tab:
            _ui.messageBox('Could not find SOLID tab')
            return
        
        # Get or create thread panel
        toolbar_panels = solid_tab.toolbarPanels
        thread_panel = toolbar_panels.itemById('ThreadPanel')
        
        if not thread_panel:
            # Try CREATE panel as fallback
            thread_panel = toolbar_panels.itemById('CreatePanel')
        
        if not thread_panel:
            _ui.messageBox('Could not find suitable panel for command')
            return
        
        # Add command to panel
        controls = thread_panel.controls
        control = controls.itemById(CMD_ID)
        
        if not control:
            control = controls.addCommand(_command_def)
            # Make it promoted (always visible)
            control.isPromoted = True
            control.isPromotedByDefault = True
        
    except:
        if _ui:
            _ui.messageBox('Failed to create UI:\n{}'.format(traceback.format_exc()))


def remove_ui():
    """Remove UI elements created by the add-in."""
    try:
        # Get the CREATE workspace
        workspaces = _ui.workspaces
        create_workspace = workspaces.itemById('FusionSolidEnvironment')
        
        if create_workspace:
            toolbar_tabs = create_workspace.toolbarTabs
            solid_tab = toolbar_tabs.itemById('SolidTab')
            
            if solid_tab:
                toolbar_panels = solid_tab.toolbarPanels
                thread_panel = toolbar_panels.itemById('ThreadPanel')
                
                if not thread_panel:
                    thread_panel = toolbar_panels.itemById('CreatePanel')
                
                if thread_panel:
                    controls = thread_panel.controls
                    control = controls.itemById(CMD_ID)
                    
                    if control:
                        control.deleteMe()
        
    except:
        if _ui:
            _ui.messageBox('Failed to remove UI:\n{}'.format(traceback.format_exc()))

