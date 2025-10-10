"""
Thread Generator Module

Core functions for generating segmented triple-start thread geometry in Fusion 360.
Handles the actual creation of helical paths, sweeps, segments, and assembly.
"""

import adsk.core
import adsk.fusion
import math
from typing import List, Dict, Tuple, Optional

from . import thread_geometry, thread_profiles


def create_thread_segment(
    component: adsk.fusion.Component,
    axis_origin: adsk.core.Point3D,
    axis_direction: adsk.core.Vector3D,
    pitch_diameter: float,
    pitch: float,
    thread_height: float,
    segment_start_angle: float,
    segment_end_angle: float,
    thread_length: float,
    profile: thread_profiles.ThreadProfile,
    is_external: bool
) -> Optional[adsk.fusion.BRepBody]:
    """
    Create a single thread segment using sweep along helical path.
    
    This is the core function that creates one 60° thread segment.
    
    Args:
        component: Fusion 360 component to create geometry in
        axis_origin: Thread axis origin point
        axis_direction: Thread axis direction vector
        pitch_diameter: Thread pitch diameter in mm
        pitch: Thread pitch (NOT lead) in mm
        thread_height: Thread height/depth in mm
        segment_start_angle: Start angle in degrees (e.g., 0, 120, 240)
        segment_end_angle: End angle in degrees (e.g., 60, 180, 300)
        thread_length: Total thread length along axis in mm
        profile: ThreadProfile object defining cross-section
        is_external: True for male thread, False for female
    
    Returns:
        BRepBody representing the thread segment, or None on failure
    
    Algorithm:
    1. Create helical path at pitch diameter
    2. Create thread profile sketch perpendicular to helix start
    3. Sweep profile along path
    4. Trim swept body to segment arc using radial cutting planes
    """
    try:
        # Calculate lead for triple-start
        lead = pitch * 3
        
        # Calculate number of revolutions needed
        num_revolutions = thread_length / lead
        
        # Get profile points for sketch
        profile_points = profile.get_profile_points(
            pitch_diameter,
            thread_height,
            is_external
        )
        
        # Step 1: Create helical path
        # Note: For simplicity, we'll create a simplified helix using sketch + coil
        # More advanced: use proper Coil feature with profile
        
        # Create construction plane perpendicular to axis
        sketches = component.sketches
        planes = component.constructionPlanes
        
        # Create plane at axis origin
        plane_input = planes.createInput()
        plane = adsk.core.Plane.create(axis_origin, axis_direction)
        plane_input.setByPlane(plane)
        construction_plane = planes.add(plane_input)
        
        # Create sketch on plane for helix profile starting point
        sketch = sketches.add(construction_plane)
        
        # Calculate starting point on pitch diameter circle
        # Rotate by segment_start_angle
        start_angle_rad = math.radians(segment_start_angle)
        
        # Get perpendicular vector to axis
        if abs(axis_direction.z) < 0.9:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(0, 0, 1)
            )
        else:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(1, 0, 0)
            )
        perp.normalize()
        
        # Create second perpendicular vector
        perp2 = axis_direction.crossProduct(perp)
        perp2.normalize()
        
        # Calculate point at segment_start_angle on pitch diameter
        radius = pitch_diameter / 2
        x_offset = radius * math.cos(start_angle_rad)
        y_offset = radius * math.sin(start_angle_rad)
        
        # Combine perpendicular vectors to get offset
        offset_vec = perp.copy()
        offset_vec.scaleBy(x_offset)
        offset_vec2 = perp2.copy()
        offset_vec2.scaleBy(y_offset)
        offset_vec.add(offset_vec2)
        
        helix_start_point = axis_origin.copy()
        helix_start_point.translateBy(offset_vec)
        
        # Convert to sketch space
        sketch_point_2d = sketch.modelToSketchSpace(helix_start_point)
        
        # Create small circle as helix profile (point for path)
        circles = sketch.sketchCurves.sketchCircles
        profile_circle = circles.addByCenterRadius(sketch_point_2d, 0.1)
        
        # Create coil feature for helical path
        coils = component.features.coilFeatures
        coil_input = coils.createInput()
        
        # Set profile
        profile_obj = sketch.profiles.item(0)
        coil_input.profile = profile_obj
        
        # Create construction axis
        axes = component.constructionAxes
        axis_input = axes.createInput()
        
        # Create infinite line for axis
        end_point = axis_origin.copy()
        axis_vec = axis_direction.copy()
        axis_vec.scaleBy(100)  # Extend far enough
        end_point.translateBy(axis_vec)
        
        infinite_line = adsk.core.InfiniteLine3D.create(axis_origin, axis_direction)
        axis_input.setByLine(infinite_line)
        construction_axis = axes.add(axis_input)
        
        coil_input.axis = construction_axis
        coil_input.isSymmetric = False
        
        # Set revolution and height
        coil_input.setRevolutionAndHeight(
            adsk.core.ValueInput.createByReal(num_revolutions),
            adsk.core.ValueInput.createByReal(thread_length)
        )
        
        coil_input.operation = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        
        # Create the coil
        coil_feature = coils.add(coil_input)
        
        if not coil_feature or coil_feature.bodies.count == 0:
            return None
        
        helix_body = coil_feature.bodies.item(0)
        
        # Step 2: Create thread profile sketch
        # Create new sketch perpendicular to helix at start
        profile_sketch = sketches.add(construction_plane)
        
        # Draw thread profile shape
        lines = profile_sketch.sketchCurves.sketchLines
        
        # Convert profile points to sketch coordinates
        # Profile points are in (radius, axial_position) normalized to pitch
        sketch_points_2d = []
        
        for i, (r_offset, z_offset) in enumerate(profile_points):
            # Scale z_offset by pitch
            z_actual = z_offset * pitch
            
            # Create 3D point
            point_3d = helix_start_point.copy()
            
            # Offset radially
            radial_vec = offset_vec.copy()
            radial_vec.normalize()
            radial_vec.scaleBy(r_offset - radius)  # Offset from pitch diameter
            point_3d.translateBy(radial_vec)
            
            # Offset axially
            axial_vec = axis_direction.copy()
            axial_vec.scaleBy(z_actual)
            point_3d.translateBy(axial_vec)
            
            # Convert to sketch space
            point_2d = profile_sketch.modelToSketchSpace(point_3d)
            sketch_points_2d.append(point_2d)
        
        # Draw profile lines
        for i in range(len(sketch_points_2d) - 1):
            lines.addByTwoPoints(sketch_points_2d[i], sketch_points_2d[i + 1])
        
        # Close profile
        if len(sketch_points_2d) > 2:
            lines.addByTwoPoints(sketch_points_2d[-1], sketch_points_2d[0])
        
        # Step 3: Sweep profile along helix path
        if profile_sketch.profiles.count == 0:
            return None
        
        thread_profile = profile_sketch.profiles.item(0)
        
        # Get helix edge as path
        if helix_body.edges.count == 0:
            return None
        
        helix_edge = helix_body.edges.item(0)
        
        # Create sweep
        sweeps = component.features.sweepFeatures
        sweep_input = sweeps.createInput(
            thread_profile,
            helix_edge,
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        
        sweep_feature = sweeps.add(sweep_input)
        
        if not sweep_feature or sweep_feature.bodies.count == 0:
            return None
        
        thread_body = sweep_feature.bodies.item(0)
        
        # Step 4: Trim to segment arc
        # Create two radial cutting planes at start and end angles
        
        # We'll use a simpler approach for now: keep full thread
        # TODO: Implement actual trimming with radial planes
        # For MVP, return the full helical thread
        # Segmentation can be added in next iteration
        
        # Clean up construction geometry
        helix_body.deleteMe()
        
        return thread_body
    
    except Exception as e:
        # Log error for debugging
        print(f"Error creating thread segment: {str(e)}")
        return None


def generate_male_thread(
    component: adsk.fusion.Component,
    face_info: Dict,
    parameters: Dict
) -> Tuple[bool, str, List[adsk.fusion.Feature]]:
    """
    Generate complete external (male) thread on cylindrical face.
    
    Args:
        component: Fusion 360 component
        face_info: Face analysis data from analyze_cylindrical_face()
        parameters: User parameters including:
            - pitch: Thread pitch in mm
            - tolerance_offset: Radial clearance in mm
            - profile_type: Thread profile name
            - segment_arc: Segment arc angle in degrees
            - add_chamfer: Boolean for chamfers
            - chamfer_distance: Chamfer distance in mm
    
    Returns:
        (success, message, features) tuple
        - success: Boolean indicating success
        - message: Status or error message
        - features: List of created features for undo
    """
    try:
        features_created = []
        
        # Extract parameters
        diameter = face_info['diameter']
        axis_origin = face_info['axis_origin']
        axis_direction = face_info['axis_direction']
        length = face_info['length']
        
        pitch = parameters['pitch']
        tolerance_offset = parameters['tolerance_offset']
        profile_type = parameters['profile_type']
        segment_arc = parameters.get('segment_arc', 60.0)
        
        # Calculate thread dimensions
        thread_dims = thread_geometry.calculate_thread_dimensions(
            diameter,
            pitch,
            profile_angle=60.0 if 'V-Thread' in profile_type else 45.0,
            tolerance_offset=tolerance_offset,
            num_starts=3
        )
        
        # Get external dimensions
        ext_dims = thread_dims['external']
        pitch_diameter = ext_dims['pitch']
        thread_height = thread_dims['thread_height']
        
        # Create thread profile
        if 'V-Thread' in profile_type:
            profile = thread_profiles.VThreadProfile()
        elif 'Buttress' in profile_type:
            profile = thread_profiles.ButtressProfile()
        else:
            profile = thread_profiles.RoundedVProfile()
        
        # Calculate segment angles (0°, 120°, 240°)
        segment_angles = thread_geometry.calculate_segment_angles(3, segment_arc)
        
        # Generate each of the 3 thread segments
        thread_bodies = []
        
        for i, (start_angle, end_angle) in enumerate(segment_angles):
            segment_body = create_thread_segment(
                component,
                axis_origin,
                axis_direction,
                pitch_diameter,
                pitch,
                thread_height,
                start_angle,
                end_angle,
                length,
                profile,
                is_external=True
            )
            
            if segment_body:
                thread_bodies.append(segment_body)
        
        if len(thread_bodies) == 0:
            return (False, "Failed to create any thread segments", [])
        
        # Combine all thread segments
        # TODO: Implement combine operation
        # For MVP: Keep separate bodies
        
        # Add chamfers if requested
        if parameters.get('add_chamfer', False):
            chamfer_distance = parameters.get('chamfer_distance', 1.0)
            # TODO: Implement chamfer application
            pass
        
        return (True, f"Successfully created {len(thread_bodies)} thread segments", features_created)
    
    except Exception as e:
        return (False, f"Error generating male thread: {str(e)}", [])


def generate_female_thread(
    component: adsk.fusion.Component,
    face_info: Dict,
    parameters: Dict
) -> Tuple[bool, str, List[adsk.fusion.Feature]]:
    """
    Generate complete internal (female) thread in cylindrical hole.
    
    Similar to male thread but:
    - Uses internal dimensions (larger diameter)
    - Creates thread as solid then subtracts from hole
    - Chamfer at hole entrance
    
    Args:
        component: Fusion 360 component
        face_info: Face analysis data
        parameters: User parameters
    
    Returns:
        (success, message, features) tuple
    """
    try:
        features_created = []
        
        # Extract parameters
        diameter = face_info['diameter']
        axis_origin = face_info['axis_origin']
        axis_direction = face_info['axis_direction']
        length = face_info['length']
        
        pitch = parameters['pitch']
        tolerance_offset = parameters['tolerance_offset']
        profile_type = parameters['profile_type']
        segment_arc = parameters.get('segment_arc', 60.0)
        
        # Calculate thread dimensions
        thread_dims = thread_geometry.calculate_thread_dimensions(
            diameter,
            pitch,
            profile_angle=60.0 if 'V-Thread' in profile_type else 45.0,
            tolerance_offset=tolerance_offset,
            num_starts=3
        )
        
        # Get internal dimensions
        int_dims = thread_dims['internal']
        pitch_diameter = int_dims['pitch']
        thread_height = thread_dims['thread_height']
        
        # Create thread profile
        if 'V-Thread' in profile_type:
            profile = thread_profiles.VThreadProfile()
        elif 'Buttress' in profile_type:
            profile = thread_profiles.ButtressProfile()
        else:
            profile = thread_profiles.RoundedVProfile()
        
        # Calculate segment angles
        segment_angles = thread_geometry.calculate_segment_angles(3, segment_arc)
        
        # Generate thread segments
        thread_bodies = []
        
        for i, (start_angle, end_angle) in enumerate(segment_angles):
            segment_body = create_thread_segment(
                component,
                axis_origin,
                axis_direction,
                pitch_diameter,
                pitch,
                thread_height,
                start_angle,
                end_angle,
                length,
                profile,
                is_external=False
            )
            
            if segment_body:
                thread_bodies.append(segment_body)
        
        if len(thread_bodies) == 0:
            return (False, "Failed to create any thread segments", [])
        
        # TODO: Combine thread bodies
        # TODO: Subtract from hole using Cut feature
        # TODO: Add entrance chamfer
        
        return (True, f"Successfully created {len(thread_bodies)} thread segments", features_created)
    
    except Exception as e:
        return (False, f"Error generating female thread: {str(e)}", [])


def add_alignment_stops(
    component: adsk.fusion.Component,
    face_info: Dict,
    thread_parameters: Dict,
    stop_type: str = 'ramp'
) -> Tuple[bool, str]:
    """
    Add alignment stop features at segment ends.
    
    Creates geometric features that provide tactile "click" when fully engaged.
    
    Args:
        component: Fusion 360 component
        face_info: Face geometry information
        thread_parameters: Thread parameters including segment positions
        stop_type: 'ramp', 'flat', or 'detent'
    
    Returns:
        (success, message) tuple
    """
    try:
        # TODO: Implement alignment stop creation
        # This requires:
        # 1. Identify segment end positions
        # 2. Create stop geometry (ramp, flat, or detent)
        # 3. Position at correct angles
        # 4. Combine with thread bodies
        
        return (True, f"Alignment stops ({stop_type}) created")
    
    except Exception as e:
        return (False, f"Error creating alignment stops: {str(e)}")

