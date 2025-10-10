"""
Create Thread Command

Main command handler for creating segmented triple-start threads.
Handles UI, user input, validation, and thread generation.
"""

import adsk.core
import adsk.fusion
import traceback
import sys
import os

# Add parent directory to path to import lib modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from lib import thread_geometry, thread_profiles, fusion_helpers, thread_generator


# Global command inputs for access across handlers
_app = adsk.core.Application.get()
_ui = _app.userInterface

# Command IDs
CMD_ID = 'TripleStartThread_CreateCommand'
CMD_NAME = 'Create Triple-Start Thread'
CMD_DESCRIPTION = 'Create segmented triple-start threads for 3D printing'

# Input IDs
INPUT_MALE_FACE = 'male_face_select'
INPUT_FEMALE_FACE = 'female_face_select'
INPUT_PROFILE_TYPE = 'profile_type'
INPUT_PITCH = 'pitch'
INPUT_TOLERANCE = 'tolerance_preset'
INPUT_TOLERANCE_CUSTOM = 'tolerance_custom'
INPUT_SEGMENT_ARC = 'segment_arc'
INPUT_ADD_CHAMFER = 'add_chamfer'
INPUT_CHAMFER_DISTANCE = 'chamfer_distance'
INPUT_ADD_STOPS = 'add_stops'
INPUT_STOP_TYPE = 'stop_type'

# Global state
_handlers = []


class CreateThreadCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    """Handler for when the command is created."""
    
    def __init__(self):
        super().__init__()
    
    def notify(self, args: adsk.core.CommandCreatedEventArgs):
        try:
            cmd = args.command
            
            # Register event handlers
            onExecute = CreateThreadCommandExecuteHandler()
            cmd.execute.add(onExecute)
            _handlers.append(onExecute)
            
            onInputChanged = InputChangedHandler()
            cmd.inputChanged.add(onInputChanged)
            _handlers.append(onInputChanged)
            
            onValidateInputs = ValidateInputsHandler()
            cmd.validateInputs.add(onValidateInputs)
            _handlers.append(onValidateInputs)
            
            # Create command inputs
            inputs = cmd.commandInputs
            
            # Face selection group
            face_group = inputs.addGroupCommandInput('face_group', 'Face Selection')
            face_group_inputs = face_group.children
            
            # Male face selection
            male_select = face_group_inputs.addSelectionInput(
                INPUT_MALE_FACE,
                'Male (External) Face',
                'Select cylindrical face for external thread'
            )
            male_select.addSelectionFilter('CylindricalFaces')
            male_select.setSelectionLimits(1, 1)
            
            # Female face selection
            female_select = face_group_inputs.addSelectionInput(
                INPUT_FEMALE_FACE,
                'Female (Internal) Face',
                'Select cylindrical face for internal thread'
            )
            female_select.addSelectionFilter('CylindricalFaces')
            female_select.setSelectionLimits(1, 1)
            
            # Thread parameters group
            param_group = inputs.addGroupCommandInput('param_group', 'Thread Parameters')
            param_group_inputs = param_group.children
            
            # Profile type dropdown
            profile_dropdown = param_group_inputs.addDropDownCommandInput(
                INPUT_PROFILE_TYPE,
                'Thread Profile',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            profile_dropdown.listItems.add('V-Thread (60°)', True)  # Default
            profile_dropdown.listItems.add('Buttress (45°)', False)
            profile_dropdown.listItems.add('Rounded V', False)
            
            # Pitch input
            pitch_input = param_group_inputs.addValueInput(
                INPUT_PITCH,
                'Pitch',
                'mm',
                adsk.core.ValueInput.createByReal(2.5)
            )
            pitch_input.tooltip = 'Geometric pitch (distance between adjacent threads). Lead will be 3× this value.'
            
            # Segment arc angle
            segment_input = param_group_inputs.addIntegerSpinnerCommandInput(
                INPUT_SEGMENT_ARC,
                'Segment Arc',
                30,
                90,
                1,
                60
            )
            segment_input.tooltip = 'Angular length of each thread segment in degrees (60° typical)'
            
            # Tolerance group
            tol_group = inputs.addGroupCommandInput('tol_group', 'Tolerances')
            tol_group_inputs = tol_group.children
            
            # Tolerance preset dropdown
            tol_dropdown = tol_group_inputs.addDropDownCommandInput(
                INPUT_TOLERANCE,
                'Tolerance Class',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            tol_dropdown.listItems.add('C15 (0.15mm - Tight)', False)
            tol_dropdown.listItems.add('C20 (0.20mm)', False)
            tol_dropdown.listItems.add('C25 (0.25mm - Standard)', True)  # Default
            tol_dropdown.listItems.add('C30 (0.30mm)', False)
            tol_dropdown.listItems.add('C40 (0.40mm - Loose)', False)
            tol_dropdown.listItems.add('Custom', False)
            
            # Custom tolerance input (initially hidden)
            custom_tol_input = tol_group_inputs.addValueInput(
                INPUT_TOLERANCE_CUSTOM,
                'Custom Offset',
                'mm',
                adsk.core.ValueInput.createByReal(0.25)
            )
            custom_tol_input.isVisible = False
            custom_tol_input.tooltip = 'Radial clearance between male and female threads'
            
            # Features group
            feat_group = inputs.addGroupCommandInput('feat_group', 'Additional Features')
            feat_group_inputs = feat_group.children
            
            # Add chamfers checkbox
            chamfer_check = feat_group_inputs.addBoolValueInput(
                INPUT_ADD_CHAMFER,
                'Add Lead-In Chamfers',
                True,
                '',
                True
            )
            chamfer_check.tooltip = 'Add beveled edges for easier thread engagement'
            
            # Chamfer distance
            chamfer_dist = feat_group_inputs.addValueInput(
                INPUT_CHAMFER_DISTANCE,
                'Chamfer Distance',
                'mm',
                adsk.core.ValueInput.createByReal(1.0)
            )
            chamfer_dist.tooltip = '45° chamfer distance'
            
            # Add alignment stops checkbox
            stops_check = feat_group_inputs.addBoolValueInput(
                INPUT_ADD_STOPS,
                'Add Alignment Stops',
                True,
                '',
                True
            )
            stops_check.tooltip = 'Add geometric features to define engagement limits (creates "click")'
            
            # Stop type dropdown
            stop_dropdown = feat_group_inputs.addDropDownCommandInput(
                INPUT_STOP_TYPE,
                'Stop Type',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            stop_dropdown.listItems.add('Ramp', True)  # Default
            stop_dropdown.listItems.add('Flat', False)
            stop_dropdown.listItems.add('Detent', False)
            stop_dropdown.tooltip = 'Type of alignment stop geometry'
            
        except:
            if _ui:
                _ui.messageBox('Failed to create command:\n{}'.format(traceback.format_exc()))


class CreateThreadCommandExecuteHandler(adsk.core.CommandEventHandler):
    """Handler for when the command is executed."""
    
    def __init__(self):
        super().__init__()
    
    def notify(self, args: adsk.core.CommandEventArgs):
        try:
            # Get command inputs
            inputs = args.command.commandInputs
            
            # Extract user inputs
            male_face_input = inputs.itemById(INPUT_MALE_FACE)
            female_face_input = inputs.itemById(INPUT_FEMALE_FACE)
            
            if male_face_input.selectionCount == 0 or female_face_input.selectionCount == 0:
                _ui.messageBox('Please select both male and female faces')
                return
            
            male_face = male_face_input.selection(0).entity
            female_face = female_face_input.selection(0).entity
            
            # Get parameters
            profile_type_input = inputs.itemById(INPUT_PROFILE_TYPE)
            profile_type = profile_type_input.selectedItem.name
            
            pitch_input = inputs.itemById(INPUT_PITCH)
            pitch = pitch_input.value
            
            segment_arc_input = inputs.itemById(INPUT_SEGMENT_ARC)
            segment_arc = segment_arc_input.value
            
            tolerance_input = inputs.itemById(INPUT_TOLERANCE)
            tolerance_name = tolerance_input.selectedItem.name
            
            # Get tolerance offset
            if 'Custom' in tolerance_name:
                custom_tol_input = inputs.itemById(INPUT_TOLERANCE_CUSTOM)
                tolerance_offset = custom_tol_input.value
            else:
                # Extract from name (e.g., "C25 (0.25mm)")
                tolerance_offset = float(tolerance_name.split('(')[1].split('mm')[0])
            
            chamfer_enabled = inputs.itemById(INPUT_ADD_CHAMFER).value
            chamfer_distance = inputs.itemById(INPUT_CHAMFER_DISTANCE).value if chamfer_enabled else 0
            
            stops_enabled = inputs.itemById(INPUT_ADD_STOPS).value
            stop_type_input = inputs.itemById(INPUT_STOP_TYPE)
            stop_type = stop_type_input.selectedItem.name if stops_enabled else None
            
            # Analyze faces
            male_info = fusion_helpers.analyze_cylindrical_face(male_face)
            female_info = fusion_helpers.analyze_cylindrical_face(female_face)
            
            if not male_info or not female_info:
                _ui.messageBox('Selected faces must be cylindrical')
                return
            
            # Validate face pair
            is_valid, error_msg = fusion_helpers.validate_face_pair(male_info, female_info)
            if not is_valid:
                _ui.messageBox(f'Face validation failed:\n{error_msg}')
                return
            
            # Calculate thread dimensions
            nominal_diameter = (male_info['diameter'] + female_info['diameter']) / 2
            thread_dims = thread_geometry.calculate_thread_dimensions(
                nominal_diameter,
                pitch,
                profile_angle=60.0 if 'V-Thread' in profile_type else 45.0,
                tolerance_offset=tolerance_offset,
                num_starts=3
            )
            
            # Validate geometry
            avg_length = (male_info['length'] + female_info['length']) / 2
            is_valid, error_msg = thread_geometry.validate_thread_geometry(
                nominal_diameter,
                pitch,
                (female_info['diameter'] - male_info['diameter']) / 2,
                avg_length,
                is_internal=False
            )
            
            if not is_valid:
                result = _ui.messageBox(
                    f'Geometry validation warnings:\n{error_msg}\n\nContinue anyway?',
                    'Validation Warning',
                    adsk.core.MessageBoxButtonTypes.YesNoButtonType
                )
                if result == adsk.core.DialogResults.DialogNo:
                    return
            
            # Prepare parameters dictionary
            generation_params = {
                'pitch': pitch,
                'tolerance_offset': tolerance_offset,
                'profile_type': profile_type,
                'segment_arc': segment_arc,
                'add_chamfer': chamfer_enabled,
                'chamfer_distance': chamfer_distance if chamfer_enabled else 0,
                'add_stops': stops_enabled,
                'stop_type': stop_type if stops_enabled else None
            }
            
            # Get component
            component = fusion_helpers.get_component_from_face(male_face)
            
            # Generate male thread
            _ui.messageBox('Generating male (external) thread...', 'Thread Generation')
            
            male_success, male_msg, male_features = thread_generator.generate_male_thread(
                component,
                male_info,
                generation_params
            )
            
            if not male_success:
                _ui.messageBox(f'Male thread generation failed:\n{male_msg}', 'Error')
                return
            
            # Generate female thread
            _ui.messageBox('Generating female (internal) thread...', 'Thread Generation')
            
            female_success, female_msg, female_features = thread_generator.generate_female_thread(
                component,
                female_info,
                generation_params
            )
            
            if not female_success:
                _ui.messageBox(f'Female thread generation failed:\n{female_msg}', 'Error')
                return
            
            # Add alignment stops if requested
            if stops_enabled:
                male_stop_success, male_stop_msg = thread_generator.add_alignment_stops(
                    component,
                    male_info,
                    generation_params,
                    stop_type
                )
                
                female_stop_success, female_stop_msg = thread_generator.add_alignment_stops(
                    component,
                    female_info,
                    generation_params,
                    stop_type
                )
            
            # Success message
            engagement_turns = thread_geometry.calculate_engagement_turns(
                avg_length,
                thread_dims['lead']
            )
            
            _ui.messageBox(
                'Thread generation complete!\n\n'
                f'Male thread: {male_msg}\n'
                f'Female thread: {female_msg}\n\n'
                f'Thread Details:\n'
                f'- Nominal diameter: {nominal_diameter:.2f}mm\n'
                f'- Pitch: {pitch}mm (Lead: {thread_dims["lead"]}mm)\n'
                f'- Profile: {profile_type}\n'
                f'- Tolerance: {tolerance_offset}mm\n'
                f'- Engagement turns: {engagement_turns:.1f}\n'
                f'- Helix angle: {thread_dims["helix_angle_deg"]:.1f}°\n\n'
                f'Next Steps:\n'
                f'1. Export both parts as STL\n'
                f'2. Slice with recommended settings (see docs)\n'
                f'3. Print and test engagement',
                'Success'
            )
            
        except:
            if _ui:
                _ui.messageBox('Failed to execute command:\n{}'.format(traceback.format_exc()))


class InputChangedHandler(adsk.core.InputChangedEventHandler):
    """Handler for when command inputs change."""
    
    def __init__(self):
        super().__init__()
    
    def notify(self, args: adsk.core.InputChangedEventArgs):
        try:
            changed_input = args.input
            inputs = args.inputs
            
            # Show/hide custom tolerance input
            if changed_input.id == INPUT_TOLERANCE:
                tolerance_dropdown = inputs.itemById(INPUT_TOLERANCE)
                custom_tol_input = inputs.itemById(INPUT_TOLERANCE_CUSTOM)
                
                if 'Custom' in tolerance_dropdown.selectedItem.name:
                    custom_tol_input.isVisible = True
                else:
                    custom_tol_input.isVisible = False
            
            # Update pitch suggestion when face is selected
            if changed_input.id == INPUT_MALE_FACE or changed_input.id == INPUT_FEMALE_FACE:
                male_input = inputs.itemById(INPUT_MALE_FACE)
                female_input = inputs.itemById(INPUT_FEMALE_FACE)
                
                if male_input.selectionCount > 0 and female_input.selectionCount > 0:
                    male_face = male_input.selection(0).entity
                    female_face = female_input.selection(0).entity
                    
                    male_info = fusion_helpers.analyze_cylindrical_face(male_face)
                    female_info = fusion_helpers.analyze_cylindrical_face(female_face)
                    
                    if male_info and female_info:
                        avg_diameter = (male_info['diameter'] + female_info['diameter']) / 2
                        suggestions = thread_geometry.suggest_thread_parameters(avg_diameter)
                        
                        # Update pitch
                        pitch_input = inputs.itemById(INPUT_PITCH)
                        pitch_input.value = suggestions['pitch']
                        
                        # Update tolerance
                        tolerance_dropdown = inputs.itemById(INPUT_TOLERANCE)
                        tol_class = suggestions['tolerance_class']
                        for i in range(tolerance_dropdown.listItems.count):
                            item = tolerance_dropdown.listItems.item(i)
                            if tol_class in item.name:
                                item.isSelected = True
                                break
            
            # Enable/disable chamfer distance based on checkbox
            if changed_input.id == INPUT_ADD_CHAMFER:
                chamfer_check = inputs.itemById(INPUT_ADD_CHAMFER)
                chamfer_dist = inputs.itemById(INPUT_CHAMFER_DISTANCE)
                chamfer_dist.isEnabled = chamfer_check.value
            
            # Enable/disable stop type based on checkbox
            if changed_input.id == INPUT_ADD_STOPS:
                stops_check = inputs.itemById(INPUT_ADD_STOPS)
                stop_type = inputs.itemById(INPUT_STOP_TYPE)
                stop_type.isEnabled = stops_check.value
            
        except:
            if _ui:
                _ui.messageBox('Failed in input changed handler:\n{}'.format(traceback.format_exc()))


class ValidateInputsHandler(adsk.core.ValidateInputsEventHandler):
    """Handler to validate command inputs."""
    
    def __init__(self):
        super().__init__()
    
    def notify(self, args: adsk.core.ValidateInputsEventArgs):
        try:
            inputs = args.firingEvent.sender.commandInputs
            
            # Check that both faces are selected
            male_input = inputs.itemById(INPUT_MALE_FACE)
            female_input = inputs.itemById(INPUT_FEMALE_FACE)
            
            if male_input.selectionCount == 0 or female_input.selectionCount == 0:
                args.areInputsValid = False
                return
            
            # Check pitch is positive
            pitch_input = inputs.itemById(INPUT_PITCH)
            if pitch_input.value <= 0:
                args.areInputsValid = False
                return
            
            args.areInputsValid = True
            
        except:
            if _ui:
                _ui.messageBox('Failed to validate inputs:\n{}'.format(traceback.format_exc()))

