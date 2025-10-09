"""
Thread Geometry Calculator Module

Provides functions to calculate thread dimensions, segment angles, and helix parameters
for triple-start threads optimized for 3D printing.

Based on ISO metric thread standards with adjustments for FDM printing tolerances.
"""

import math
from typing import Dict, List, Tuple


def calculate_thread_dimensions(
    nominal_diameter: float,
    pitch: float,
    profile_angle: float = 60.0,
    tolerance_offset: float = 0.25,
    num_starts: int = 3
) -> Dict:
    """
    Calculate major, pitch, and minor diameters for internal/external threads.
    
    Args:
        nominal_diameter: Nominal thread diameter in mm
        pitch: Geometric pitch (distance between adjacent threads) in mm
        profile_angle: Thread flank angle in degrees (60° for V-thread, 45° for buttress)
        tolerance_offset: Radial clearance for 3D printing in mm (0.20-0.30 typical)
        num_starts: Number of thread starts (3 for triple-start)
    
    Returns:
        Dictionary containing:
        {
            'external': {'major': float, 'pitch': float, 'minor': float},
            'internal': {'major': float, 'pitch': float, 'minor': float},
            'thread_height': float,
            'lead': float,
            'pitch': float,
            'helix_angle_deg': float
        }
    
    Thread geometry calculations based on ISO metric thread formulas:
    - Thread height: H = Pitch / (2 × tan(angle/2))
    - Pitch diameter: D_pitch = D_major - (3/8) × H
    - Minor diameter: D_minor = D_major - (5/8) × H
    """
    # Calculate thread height using geometric pitch
    half_angle_rad = math.radians(profile_angle / 2)
    H = (1 / math.tan(half_angle_rad)) * (pitch / 2)
    
    # Calculate lead for multi-start thread
    lead = pitch * num_starts
    
    # Calculate diameters using standard metric thread formulas
    pitch_diameter = nominal_diameter - 2 * (3 * H / 8)
    minor_diameter = nominal_diameter - 2 * (5 * H / 8)
    
    # Calculate helix angle
    helix_angle_rad = math.atan(lead / (math.pi * pitch_diameter))
    helix_angle_deg = math.degrees(helix_angle_rad)
    
    # External thread (male) - reduce diameters by tolerance offset
    external = {
        'major': nominal_diameter - tolerance_offset,
        'pitch': pitch_diameter - tolerance_offset,
        'minor': minor_diameter - tolerance_offset
    }
    
    # Internal thread (female) - increase diameters by tolerance offset
    internal = {
        'major': nominal_diameter + tolerance_offset,
        'pitch': pitch_diameter + tolerance_offset,
        'minor': minor_diameter + tolerance_offset,
        'tap_drill': nominal_diameter - pitch  # Recommended drill size
    }
    
    return {
        'external': external,
        'internal': internal,
        'thread_height': H,
        'lead': lead,
        'pitch': pitch,
        'helix_angle_deg': helix_angle_deg,
        'profile_angle': profile_angle
    }


def calculate_segment_angles(
    num_starts: int = 3,
    segment_arc_degrees: float = 60.0
) -> List[Tuple[float, float]]:
    """
    Calculate start/end angles for each thread segment.
    
    For triple-start threads with equal spacing:
    - 3 segments positioned at 0°, 120°, 240°
    - Each segment spans the specified arc length
    - Gaps between segments provide clearance for engagement
    
    Args:
        num_starts: Number of thread starts (default: 3)
        segment_arc_degrees: Arc length of each segment in degrees (default: 60°)
    
    Returns:
        List of (start_angle, end_angle) tuples in degrees
        
    Example:
        For 3-start with 60° segments and 60° gaps:
        Returns: [(0, 60), (120, 180), (240, 300)]
    """
    spacing = 360.0 / num_starts  # Angular spacing between starts
    segments = []
    
    for i in range(num_starts):
        start_angle = i * spacing
        end_angle = start_angle + segment_arc_degrees
        segments.append((start_angle, end_angle))
    
    return segments


def calculate_helix_parameters(
    diameter: float,
    pitch: float,
    length: float,
    starts: int = 3
) -> Dict:
    """
    Calculate helix parameters for thread generation.
    
    Args:
        diameter: Thread pitch diameter in mm
        pitch: Geometric pitch (not lead) in mm
        length: Thread length along axis in mm
        starts: Number of thread starts (default: 3)
    
    Returns:
        Dictionary containing:
        {
            'lead': float,              # Axial advance per revolution
            'helix_angle_deg': float,   # Helix angle from horizontal
            'num_revolutions': float,   # Number of complete turns
            'pitch_circumference': float, # Circumference at pitch diameter
            'total_helix_length': float  # Total length along helical path
        }
    """
    lead = pitch * starts
    pitch_circumference = math.pi * diameter
    
    # Helix angle calculation: tan(θ) = lead / (π × D_pitch)
    helix_angle_rad = math.atan(lead / pitch_circumference)
    helix_angle_deg = math.degrees(helix_angle_rad)
    
    # Number of complete revolutions
    num_revolutions = length / lead
    
    # Total length along helical path (3D spiral length)
    # Using Pythagorean theorem for each revolution
    helix_length_per_rev = math.sqrt(pitch_circumference**2 + lead**2)
    total_helix_length = helix_length_per_rev * num_revolutions
    
    return {
        'lead': lead,
        'helix_angle_deg': helix_angle_deg,
        'num_revolutions': num_revolutions,
        'pitch_circumference': pitch_circumference,
        'total_helix_length': total_helix_length
    }


def suggest_thread_parameters(diameter: float) -> Dict:
    """
    Suggest appropriate thread parameters based on diameter.
    
    Uses the TRIPLE_START_MAP from the XML generator as reference.
    
    Args:
        diameter: Nominal thread diameter in mm
    
    Returns:
        Dictionary with suggested parameters:
        {
            'pitch': float,
            'lead': float,
            'tolerance_class': str,
            'tolerance_offset': float,
            'segment_arc': float
        }
    """
    # Triple-start thread pitch suggestions (from triple_start_threads.py)
    pitch_map = {
        (12.0, 15.0): 1.5,
        (15.0, 19.0): 2.0,
        (19.0, 25.0): 2.5,
        (25.0, 29.0): 3.0,
        (29.0, 34.0): 3.5,
        (34.0, 40.0): 4.0,
        (40.0, 46.0): 4.5,
        (46.0, 53.0): 5.0,
        (53.0, 59.0): 5.5,
        (59.0, 65.0): 6.0,
    }
    
    # Find appropriate pitch
    pitch = 2.0  # Default fallback
    for (min_dia, max_dia), suggested_pitch in pitch_map.items():
        if min_dia <= diameter < max_dia:
            pitch = suggested_pitch
            break
    
    # Suggest tolerance class based on size
    if diameter < 20:
        tolerance_class = "C20"
        tolerance_offset = 0.20
    elif diameter < 40:
        tolerance_class = "C25"
        tolerance_offset = 0.25
    else:
        tolerance_class = "C30"
        tolerance_offset = 0.30
    
    return {
        'pitch': pitch,
        'lead': pitch * 3,  # Triple-start
        'tolerance_class': tolerance_class,
        'tolerance_offset': tolerance_offset,
        'segment_arc': 60.0,  # Default 60° segments
        'gap_arc': 60.0       # Default 60° gaps
    }


def calculate_thread_depth(
    pitch: float,
    profile_angle: float = 60.0,
    depth_ratio: float = 0.625
) -> float:
    """
    Calculate thread depth based on pitch and profile angle.
    
    Args:
        pitch: Thread pitch in mm
        profile_angle: Thread flank angle in degrees
        depth_ratio: Depth as fraction of theoretical height (default: 5/8 for ISO metric)
    
    Returns:
        Thread depth in mm
    """
    half_angle_rad = math.radians(profile_angle / 2)
    H = (1 / math.tan(half_angle_rad)) * (pitch / 2)
    return H * depth_ratio


def validate_thread_geometry(
    nominal_diameter: float,
    pitch: float,
    wall_thickness: float,
    thread_length: float,
    is_internal: bool = False
) -> Tuple[bool, str]:
    """
    Validate that thread geometry is feasible for 3D printing.
    
    Args:
        nominal_diameter: Thread diameter in mm
        pitch: Thread pitch in mm
        wall_thickness: Wall thickness for internal threads, shaft diameter for external
        thread_length: Length of threaded section in mm
        is_internal: True for internal (female) threads
    
    Returns:
        (is_valid, error_message) tuple
    """
    errors = []
    
    # Check minimum diameter
    if nominal_diameter < 8:
        errors.append(f"Diameter {nominal_diameter}mm may be too small for reliable printing")
    
    # Check pitch range
    if pitch < 1.0 or pitch > 8.0:
        errors.append(f"Pitch {pitch}mm outside recommended range (1.0-8.0mm)")
    
    # Check thread depth vs wall thickness for internal threads
    if is_internal:
        thread_depth = calculate_thread_depth(pitch)
        if wall_thickness < thread_depth * 1.5:
            errors.append(f"Insufficient wall thickness ({wall_thickness}mm) for thread depth ({thread_depth:.2f}mm)")
    
    # Check minimum thread length (at least 1.5 turns for triple-start)
    lead = pitch * 3
    min_length = lead * 1.5
    if thread_length < min_length:
        errors.append(f"Thread length ({thread_length}mm) should be at least {min_length:.1f}mm for proper engagement")
    
    # Check helix angle (should be < 15° from horizontal for printability)
    helix_params = calculate_helix_parameters(nominal_diameter, pitch, thread_length, 3)
    if helix_params['helix_angle_deg'] > 15:
        errors.append(f"Helix angle ({helix_params['helix_angle_deg']:.1f}°) may be too steep for vertical printing")
    
    if errors:
        return (False, "; ".join(errors))
    
    return (True, "")


def calculate_engagement_turns(
    thread_length: float,
    lead: float
) -> float:
    """
    Calculate how many turns are required to fully engage the thread.
    
    Args:
        thread_length: Length of threaded section in mm
        lead: Thread lead (pitch × starts) in mm
    
    Returns:
        Number of turns for full engagement
    """
    return thread_length / lead

