"""
Thread Profile Definitions Module

Provides classes for different thread profile types with cross-section geometry
optimized for 3D printing.

Supported profiles:
- V-Thread (60° metric standard)
- Buttress (45° asymmetric for jar lids)
- Custom (user-defined angles)
"""

import math
from typing import List, Tuple
from abc import ABC, abstractmethod


class ThreadProfile(ABC):
    """Base class for thread profile definitions."""
    
    @abstractmethod
    def get_profile_points(
        self,
        pitch_diameter: float,
        thread_height: float,
        is_external: bool
    ) -> List[Tuple[float, float]]:
        """
        Get profile sketch points for thread cross-section.
        
        Args:
            pitch_diameter: Thread pitch diameter in mm
            thread_height: Thread height (depth) in mm
            is_external: True for external thread, False for internal
        
        Returns:
            List of (radial_offset, axial_position) tuples defining profile shape
        """
        pass
    
    @abstractmethod
    def get_profile_name(self) -> str:
        """Get human-readable profile name."""
        pass


class VThreadProfile(ThreadProfile):
    """
    60° V-Thread Profile (ISO Metric Standard)
    
    Symmetric profile with 60° flank angle, suitable for general-purpose threads.
    """
    
    def __init__(self, crest_flat_ratio: float = 0.125, root_flat_ratio: float = 0.125):
        """
        Initialize V-thread profile.
        
        Args:
            crest_flat_ratio: Flat at crest as fraction of pitch (default: 1/8)
            root_flat_ratio: Flat at root as fraction of pitch (default: 1/8)
        """
        self.crest_flat_ratio = crest_flat_ratio
        self.root_flat_ratio = root_flat_ratio
        self.flank_angle = 60.0
    
    def get_profile_points(
        self,
        pitch_diameter: float,
        thread_height: float,
        is_external: bool
    ) -> List[Tuple[float, float]]:
        """
        Generate V-thread profile points.
        
        Profile structure (external):
        - Major diameter (crest) with small flat
        - 60° flanks on both sides
        - Minor diameter (root) with small flat
        
        Returns points in order: root → left flank → crest → right flank → root
        """
        # Calculate radii
        major_radius = pitch_diameter / 2 + thread_height * 3/8
        pitch_radius = pitch_diameter / 2
        minor_radius = pitch_diameter / 2 - thread_height * 5/8
        
        # For internal threads, invert the profile
        if not is_external:
            major_radius, minor_radius = minor_radius, major_radius
        
        # Calculate axial positions based on 60° angle
        # tan(30°) = (axial_distance/2) / (radial_distance)
        half_pitch = 0.5  # Normalized to pitch
        crest_flat = half_pitch * self.crest_flat_ratio
        root_flat = half_pitch * self.root_flat_ratio
        
        # Flank spans from edge of crest flat to edge of root flat
        flank_axial = half_pitch - crest_flat/2 - root_flat/2
        
        points = [
            # Start at root (left side)
            (minor_radius, -half_pitch),
            (minor_radius, -root_flat/2),
            
            # Left flank (rising)
            (major_radius, crest_flat/2),
            
            # Crest flat
            (major_radius, crest_flat/2),
            (major_radius, -crest_flat/2),
            
            # Right flank (descending)
            (minor_radius, -root_flat/2),
            (minor_radius, half_pitch),
        ]
        
        return points
    
    def get_profile_name(self) -> str:
        return "V-Thread (60°)"


class ButtressProfile(ThreadProfile):
    """
    45° Buttress Thread Profile
    
    Asymmetric profile optimized for one-way loading (jar lids, bottle caps).
    - Load-bearing flank: 7° from vertical
    - Following flank: 45° from vertical
    """
    
    def __init__(self, load_flank_angle: float = 7.0, following_flank_angle: float = 45.0):
        """
        Initialize buttress profile.
        
        Args:
            load_flank_angle: Angle of load-bearing flank from vertical (default: 7°)
            following_flank_angle: Angle of following flank from vertical (default: 45°)
        """
        self.load_flank_angle = load_flank_angle
        self.following_flank_angle = following_flank_angle
    
    def get_profile_points(
        self,
        pitch_diameter: float,
        thread_height: float,
        is_external: bool
    ) -> List[Tuple[float, float]]:
        """
        Generate buttress profile points.
        
        Asymmetric profile with gentle load flank and steeper following flank.
        """
        # Height calculation for buttress
        # Using simplified 0.27 × pitch depth ratio from buttress threads
        major_radius = pitch_diameter / 2 + thread_height * 0.5
        minor_radius = pitch_diameter / 2 - thread_height * 0.5
        
        if not is_external:
            major_radius, minor_radius = minor_radius, major_radius
        
        half_pitch = 0.5
        
        # Calculate axial offsets based on flank angles
        load_flank_offset = thread_height * math.tan(math.radians(self.load_flank_angle))
        follow_flank_offset = thread_height * math.tan(math.radians(self.following_flank_angle))
        
        # Crest and root flats
        crest_flat = half_pitch * 0.15
        root_flat = half_pitch * 0.1
        
        points = [
            # Root (start)
            (minor_radius, -half_pitch),
            (minor_radius, -half_pitch + root_flat),
            
            # Load flank (gentle slope)
            (major_radius, crest_flat / 2),
            
            # Crest flat
            (major_radius, crest_flat / 2),
            (major_radius, -crest_flat / 2),
            
            # Following flank (steeper)
            (minor_radius, -half_pitch + root_flat),
            (minor_radius, half_pitch),
        ]
        
        return points
    
    def get_profile_name(self) -> str:
        return f"Buttress ({self.load_flank_angle}°/{self.following_flank_angle}°)"


class CustomProfile(ThreadProfile):
    """
    Custom Thread Profile
    
    Allows user to define custom flank angles and proportions.
    """
    
    def __init__(
        self,
        flank_angle: float,
        crest_flat_ratio: float = 0.15,
        root_flat_ratio: float = 0.15,
        depth_ratio: float = 0.625
    ):
        """
        Initialize custom profile.
        
        Args:
            flank_angle: Thread flank angle in degrees (measured from vertical)
            crest_flat_ratio: Flat at crest as fraction of pitch
            root_flat_ratio: Flat at root as fraction of pitch
            depth_ratio: Thread depth as fraction of theoretical height
        """
        self.flank_angle = flank_angle
        self.crest_flat_ratio = crest_flat_ratio
        self.root_flat_ratio = root_flat_ratio
        self.depth_ratio = depth_ratio
    
    def get_profile_points(
        self,
        pitch_diameter: float,
        thread_height: float,
        is_external: bool
    ) -> List[Tuple[float, float]]:
        """Generate custom profile points based on specified angles."""
        adjusted_height = thread_height * self.depth_ratio
        
        major_radius = pitch_diameter / 2 + adjusted_height / 2
        minor_radius = pitch_diameter / 2 - adjusted_height / 2
        
        if not is_external:
            major_radius, minor_radius = minor_radius, major_radius
        
        half_pitch = 0.5
        crest_flat = half_pitch * self.crest_flat_ratio
        root_flat = half_pitch * self.root_flat_ratio
        
        points = [
            (minor_radius, -half_pitch),
            (minor_radius, -root_flat/2),
            (major_radius, crest_flat/2),
            (major_radius, crest_flat/2),
            (major_radius, -crest_flat/2),
            (minor_radius, -root_flat/2),
            (minor_radius, half_pitch),
        ]
        
        return points
    
    def get_profile_name(self) -> str:
        return f"Custom ({self.flank_angle}°)"


class RoundedVProfile(ThreadProfile):
    """
    Rounded V-Thread Profile
    
    V-thread with rounded crest and root for improved 3D printability and strength.
    """
    
    def __init__(
        self,
        crest_radius_ratio: float = 0.15,
        root_radius_ratio: float = 0.20
    ):
        """
        Initialize rounded V-thread profile.
        
        Args:
            crest_radius_ratio: Crest rounding radius as fraction of pitch
            root_radius_ratio: Root rounding radius as fraction of pitch
        """
        self.crest_radius_ratio = crest_radius_ratio
        self.root_radius_ratio = root_radius_ratio
        self.flank_angle = 60.0
    
    def get_profile_points(
        self,
        pitch_diameter: float,
        thread_height: float,
        is_external: bool
    ) -> List[Tuple[float, float]]:
        """
        Generate rounded V-thread profile.
        
        Note: Actual arc creation for rounded sections would be done in Fusion 360
        using sketch arcs. This returns control points for the profile.
        """
        major_radius = pitch_diameter / 2 + thread_height * 3/8
        pitch_radius = pitch_diameter / 2
        minor_radius = pitch_diameter / 2 - thread_height * 5/8
        
        if not is_external:
            major_radius, minor_radius = minor_radius, major_radius
        
        half_pitch = 0.5
        
        # Simplified points - actual rounding done via sketch arcs in Fusion
        points = [
            (minor_radius, -half_pitch),
            (minor_radius + thread_height * self.root_radius_ratio, -half_pitch * 0.8),
            (major_radius - thread_height * self.crest_radius_ratio, half_pitch * 0.2),
            (major_radius, 0),
            (major_radius - thread_height * self.crest_radius_ratio, -half_pitch * 0.2),
            (minor_radius + thread_height * self.root_radius_ratio, half_pitch * 0.8),
            (minor_radius, half_pitch),
        ]
        
        return points
    
    def get_profile_name(self) -> str:
        return "Rounded V-Thread"


# Profile factory function
def create_profile(profile_type: str, **kwargs) -> ThreadProfile:
    """
    Factory function to create thread profile instances.
    
    Args:
        profile_type: Profile type name ("v-thread", "buttress", "custom", "rounded-v")
        **kwargs: Profile-specific parameters
    
    Returns:
        ThreadProfile instance
    
    Raises:
        ValueError: If profile_type is not recognized
    """
    profile_type = profile_type.lower()
    
    if profile_type == "v-thread":
        return VThreadProfile(**kwargs)
    elif profile_type == "buttress":
        return ButtressProfile(**kwargs)
    elif profile_type == "custom":
        return CustomProfile(**kwargs)
    elif profile_type == "rounded-v":
        return RoundedVProfile(**kwargs)
    else:
        raise ValueError(f"Unknown profile type: {profile_type}")


# Preset profile configurations
PROFILE_PRESETS = {
    "V-Thread Standard": {
        "type": "v-thread",
        "params": {"crest_flat_ratio": 0.125, "root_flat_ratio": 0.125}
    },
    "Buttress Jar Lid": {
        "type": "buttress",
        "params": {"load_flank_angle": 7.0, "following_flank_angle": 45.0}
    },
    "Rounded V (Print-Friendly)": {
        "type": "rounded-v",
        "params": {"crest_radius_ratio": 0.15, "root_radius_ratio": 0.20}
    },
    "Custom 30° Shallow": {
        "type": "custom",
        "params": {"flank_angle": 30.0, "depth_ratio": 0.35}
    }
}

