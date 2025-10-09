"""
Fusion 360 API Helper Functions

Provides high-level functions to interact with Fusion 360 API for creating
thread geometry, including helical paths, sweeps, patterns, and chamfers.

This module abstracts common Fusion 360 operations for cleaner code.
"""

import adsk.core
import adsk.fusion
import math
from typing import List, Tuple, Optional, Dict


def analyze_cylindrical_face(face: adsk.fusion.BRepFace) -> Optional[Dict]:
    """
    Analyze a cylindrical face to extract geometry information.
    
    Args:
        face: BRepFace to analyze
    
    Returns:
        Dictionary with face geometry or None if not cylindrical:
        {
            'diameter': float,
            'radius': float,
            'axis_origin': Point3D,
            'axis_direction': Vector3D,
            'length': float,
            'is_internal': bool  # True for holes, False for shafts
        }
    """
    try:
        # Check if face is cylindrical
        if face.geometry.surfaceType != adsk.core.SurfaceTypes.CylinderSurfaceType:
            return None
        
        cylinder = adsk.core.Cylinder.cast(face.geometry)
        if not cylinder:
            return None
        
        # Get cylinder properties
        radius = cylinder.radius
        diameter = radius * 2
        axis_origin = cylinder.origin
        axis_direction = cylinder.axis
        
        # Determine if internal (hole) or external (shaft)
        # Internal faces have normals pointing inward
        evaluator = face.evaluator
        _, normal = evaluator.getNormalAtPoint(evaluator.parametricRange().minPoint)
        
        # If normal points away from axis, it's internal
        to_axis = axis_origin.vectorTo(face.pointOnFace)
        is_internal = normal.dotProduct(to_axis) > 0
        
        # Calculate face length along axis
        bbox = face.boundingBox
        length_vector = bbox.maxPoint.vectorTo(bbox.minPoint)
        length = abs(length_vector.dotProduct(axis_direction))
        
        return {
            'diameter': diameter,
            'radius': radius,
            'axis_origin': axis_origin,
            'axis_direction': axis_direction,
            'length': length,
            'is_internal': is_internal,
            'face': face
        }
    
    except Exception:
        return None


def validate_face_pair(
    male_face_info: Dict,
    female_face_info: Dict,
    tolerance: float = 0.1
) -> Tuple[bool, str]:
    """
    Validate that two cylindrical faces are compatible for threading.
    
    Args:
        male_face_info: Analysis result for male (external) face
        female_face_info: Analysis result for female (internal) face
        tolerance: Tolerance for axis alignment check in mm
    
    Returns:
        (is_valid, error_message) tuple
    """
    errors = []
    
    # Check that male is external and female is internal
    if male_face_info['is_internal']:
        errors.append("Male face must be external (shaft), not internal (hole)")
    
    if not female_face_info['is_internal']:
        errors.append("Female face must be internal (hole), not external (shaft)")
    
    # Check diameter compatibility
    if male_face_info['diameter'] >= female_face_info['diameter']:
        errors.append(
            f"Male diameter ({male_face_info['diameter']:.2f}mm) must be smaller than "
            f"female diameter ({female_face_info['diameter']:.2f}mm)"
        )
    
    # Check if axes are parallel
    dot_product = abs(male_face_info['axis_direction'].dotProduct(
        female_face_info['axis_direction']
    ))
    if dot_product < 0.999:  # ~2.5° tolerance
        errors.append("Face axes must be parallel")
    
    # Check minimum wall thickness for threads
    clearance = (female_face_info['diameter'] - male_face_info['diameter']) / 2
    if clearance < 1.0:
        errors.append(
            f"Insufficient clearance ({clearance:.2f}mm) for thread geometry. "
            f"Minimum 1.0mm recommended"
        )
    
    # Check minimum length
    min_length = min(male_face_info['length'], female_face_info['length'])
    if min_length < 5.0:
        errors.append(f"Thread length ({min_length:.2f}mm) too short. Minimum 5mm recommended")
    
    if errors:
        return (False, "; ".join(errors))
    
    return (True, "")


def create_construction_axis(
    component: adsk.fusion.Component,
    origin: adsk.core.Point3D,
    direction: adsk.core.Vector3D,
    length: float = 100.0
) -> adsk.fusion.ConstructionAxis:
    """
    Create a construction axis for use as sweep path axis.
    
    Args:
        component: Component to create axis in
        origin: Axis origin point
        direction: Axis direction vector
        length: Axis length (default: 100mm)
    
    Returns:
        ConstructionAxis object
    """
    try:
        axes = component.constructionAxes
        axis_input = axes.createInput()
        
        # Create line geometry for the axis
        end_point = origin.copy()
        end_point.translateBy(direction.asArray())
        
        # Use by-two-points method
        axis_input.setByLine(
            adsk.core.InfiniteLine3D.create(origin, direction)
        )
        
        return axes.add(axis_input)
    
    except Exception as e:
        raise RuntimeError(f"Failed to create construction axis: {str(e)}")


def create_helical_path(
    component: adsk.fusion.Component,
    axis_origin: adsk.core.Point3D,
    axis_direction: adsk.core.Vector3D,
    radius: float,
    pitch: float,
    length: float,
    revolutions: float,
    start_angle_degrees: float = 0.0
) -> adsk.fusion.Path:
    """
    Create a helical path for thread sweep.
    
    Note: Fusion 360's Coil feature creates a helical curve that can be used as a sweep path.
    
    Args:
        component: Component to create path in
        axis_origin: Helix axis origin
        axis_direction: Helix axis direction
        radius: Helix radius (typically pitch diameter / 2)
        pitch: Axial distance per revolution
        length: Total helix length along axis
        revolutions: Number of complete revolutions
        start_angle_degrees: Starting angular offset (0°, 120°, or 240° for triple-start)
    
    Returns:
        Path object for sweep operation
    """
    try:
        # Create sketch plane perpendicular to axis
        sketches = component.sketches
        
        # Create construction plane at origin
        planes = component.constructionPlanes
        plane_input = planes.createInput()
        
        # Create plane from point and normal
        plane_input.setByPlane(
            adsk.core.Plane.create(axis_origin, axis_direction)
        )
        plane = planes.add(plane_input)
        
        # Create sketch on plane
        sketch = sketches.add(plane)
        
        # Create circle at radius distance from axis
        # Rotate start point by start_angle
        start_angle_rad = math.radians(start_angle_degrees)
        
        # Calculate perpendicular vector to axis for positioning
        if abs(axis_direction.z) < 0.9:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(0, 0, 1)
            )
        else:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(1, 0, 0)
            )
        perp.normalize()
        
        # Rotate perpendicular vector by start angle
        # Create start point for helix
        start_point = axis_origin.copy()
        offset_vec = perp.copy()
        offset_vec.scaleBy(radius)
        start_point.translateBy(offset_vec)
        
        # Draw point at helix start
        sketch_point = sketch.sketchPoints.add(
            sketch.modelToSketchSpace(start_point)
        )
        
        # Create coil feature
        features = component.features
        coils = features.coilFeatures
        coil_input = coils.createInput()
        
        # Set coil profile (the point)
        profile = sketch.profiles.item(0) if sketch.profiles.count > 0 else None
        if not profile:
            # Create a small circle as profile
            circle = sketch.sketchCurves.sketchCircles.addByCenterRadius(
                sketch.modelToSketchSpace(start_point),
                0.1  # Small radius for path
            )
            profile = sketch.profiles.item(0)
        
        coil_input.profile = profile
        coil_input.axis = create_construction_axis(
            component, axis_origin, axis_direction
        )
        
        # Set coil parameters
        coil_input.operation = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        coil_input.isSymmetric = False
        
        # Revolution and height
        coil_input.setRevolutionAndHeight(
            adsk.core.ValueInput.createByReal(revolutions),
            adsk.core.ValueInput.createByReal(length)
        )
        
        # Create the coil
        coil = coils.add(coil_input)
        
        # Return the edge of the coil as path
        # The coil body's edges contain the helical curve
        if coil.bodies.count > 0:
            body = coil.bodies.item(0)
            if body.edges.count > 0:
                edge = body.edges.item(0)
                # Create path from edge
                path = component.features.createPath(edge)
                return path
        
        return None
    
    except Exception as e:
        raise RuntimeError(f"Failed to create helical path: {str(e)}")


def create_thread_profile_sketch(
    component: adsk.fusion.Component,
    profile_points: List[Tuple[float, float]],
    pitch_diameter: float,
    axis_origin: adsk.core.Point3D,
    axis_direction: adsk.core.Vector3D
) -> adsk.fusion.Profile:
    """
    Create a sketch profile for thread cross-section.
    
    Args:
        component: Component to create sketch in
        profile_points: List of (radial_offset, axial_position) tuples
        pitch_diameter: Thread pitch diameter
        axis_origin: Thread axis origin
        axis_direction: Thread axis direction
    
    Returns:
        Profile object for sweep operation
    """
    try:
        # Create sketch plane perpendicular to thread direction
        sketches = component.sketches
        
        # Create plane
        planes = component.constructionPlanes
        plane_input = planes.createInput()
        plane_input.setByPlane(
            adsk.core.Plane.create(axis_origin, axis_direction)
        )
        plane = planes.add(plane_input)
        
        # Create sketch
        sketch = sketches.add(plane)
        
        # Convert profile points to sketch coordinates
        # Profile points are in (radius, axial_position) format
        # Need to convert to 2D sketch space
        
        lines = sketch.sketchCurves.sketchLines
        
        # Draw profile
        prev_point = None
        for i, (radius, axial_pos) in enumerate(profile_points):
            # Create 3D point
            point_3d = axis_origin.copy()
            
            # Offset radially and axially
            # This needs proper coordinate transformation
            # For now, create simple profile
            sketch_point = adsk.core.Point3D.create(radius, axial_pos, 0)
            sketch_point_2d = sketch.modelToSketchSpace(sketch_point)
            
            if prev_point:
                lines.addByTwoPoints(prev_point, sketch_point_2d)
            
            prev_point = sketch_point_2d
        
        # Close the profile
        if len(profile_points) > 0:
            first_point = sketch.modelToSketchSpace(
                adsk.core.Point3D.create(
                    profile_points[0][0],
                    profile_points[0][1],
                    0
                )
            )
            lines.addByTwoPoints(prev_point, first_point)
        
        # Return the profile
        if sketch.profiles.count > 0:
            return sketch.profiles.item(0)
        
        return None
    
    except Exception as e:
        raise RuntimeError(f"Failed to create thread profile sketch: {str(e)}")


def create_radial_plane(
    component: adsk.fusion.Component,
    axis_origin: adsk.core.Point3D,
    axis_direction: adsk.core.Vector3D,
    angle_degrees: float
) -> adsk.fusion.ConstructionPlane:
    """
    Create a radial construction plane at specified angle.
    
    Used for trimming thread segments.
    
    Args:
        component: Component to create plane in
        axis_origin: Axis origin point
        axis_direction: Axis direction vector
        angle_degrees: Angle from reference direction
    
    Returns:
        ConstructionPlane object
    """
    try:
        planes = component.constructionPlanes
        plane_input = planes.createInput()
        
        # Create plane containing the axis and rotated by angle
        # Calculate perpendicular vector
        if abs(axis_direction.z) < 0.9:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(0, 0, 1)
            )
        else:
            perp = axis_direction.crossProduct(
                adsk.core.Vector3D.create(1, 0, 0)
            )
        perp.normalize()
        
        # Rotate perpendicular vector by angle
        # (rotation matrix application would go here)
        # For now, simplified
        
        plane_input.setByPlane(
            adsk.core.Plane.create(axis_origin, perp)
        )
        
        return planes.add(plane_input)
    
    except Exception as e:
        raise RuntimeError(f"Failed to create radial plane: {str(e)}")


def apply_chamfer(
    component: adsk.fusion.Component,
    edges: List[adsk.fusion.BRepEdge],
    distance: float,
    angle_degrees: float = 45.0
) -> adsk.fusion.ChamferFeature:
    """
    Apply chamfer to edges.
    
    Args:
        component: Component containing edges
        edges: List of edges to chamfer
        distance: Chamfer distance
        angle_degrees: Chamfer angle (default: 45°)
    
    Returns:
        ChamferFeature object
    """
    try:
        chamfers = component.features.chamferFeatures
        chamfer_input = chamfers.createInput2()
        
        # Create edge collection
        edge_collection = adsk.core.ObjectCollection.create()
        for edge in edges:
            edge_collection.add(edge)
        
        chamfer_input.chamferEdgeSets.addEqualDistanceChamferEdgeSet(
            edge_collection,
            adsk.core.ValueInput.createByReal(distance),
            True  # Is distance
        )
        
        return chamfers.add(chamfer_input)
    
    except Exception as e:
        raise RuntimeError(f"Failed to apply chamfer: {str(e)}")


def create_circular_pattern(
    component: adsk.fusion.Component,
    input_features: List,
    axis: adsk.fusion.ConstructionAxis,
    count: int,
    angle_degrees: float = 360.0
) -> adsk.fusion.CircularPatternFeature:
    """
    Create circular pattern of features.
    
    Args:
        component: Component to create pattern in
        input_features: Features to pattern
        axis: Rotation axis
        count: Number of instances (including original)
        angle_degrees: Total angle to span (default: 360° for full circle)
    
    Returns:
        CircularPatternFeature object
    """
    try:
        patterns = component.features.circularPatternFeatures
        pattern_input = patterns.createInput(
            input_features,
            axis
        )
        
        pattern_input.quantity = adsk.core.ValueInput.createByReal(count)
        pattern_input.totalAngle = adsk.core.ValueInput.createByString(
            f"{angle_degrees} deg"
        )
        pattern_input.isSymmetric = False
        
        return patterns.add(pattern_input)
    
    except Exception as e:
        raise RuntimeError(f"Failed to create circular pattern: {str(e)}")


def get_component_from_face(face: adsk.fusion.BRepFace) -> adsk.fusion.Component:
    """
    Get the component that owns a face.
    
    Args:
        face: BRepFace
    
    Returns:
        Component containing the face
    """
    body = face.body
    if body:
        occurrence = body.assemblyContext
        if occurrence:
            return occurrence.component
    
    # If no assembly context, get from design
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    return design.rootComponent

