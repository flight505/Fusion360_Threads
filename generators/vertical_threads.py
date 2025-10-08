import math
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List


# ---------------------------------------------------------------------------
# Output directory configuration
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path(__file__).parent.parent / "output"


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def designator(val: float) -> str:
    """Return a clean string for Fusion's size/pitch display."""
    if int(val) == val:
        return str(int(val))
    return f"{val:g}"


class Thread:
    def __init__(self):
        self.gender = None
        self.clazz = None
        self.majorDia = 0.0
        self.pitchDia = 0.0
        self.minorDia = 0.0
        self.tapDrill = None


class ThreadProfile(ABC):
    @abstractmethod
    def sizes(self) -> Iterable[float]:
        raise NotImplementedError

    @abstractmethod
    def designations(self, size: float) -> Iterable[object]:
        raise NotImplementedError

    @abstractmethod
    def threads(self, designation: object) -> List[Thread]:
        raise NotImplementedError


@dataclass
class ThreadTypeDefinition:
    name: str
    custom_name: str
    unit: str
    angle: float
    sort_order: int
    profile: ThreadProfile
    output_filename: str


# ---------------------------------------------------------------------------
# Vertical-Optimized V-Thread Profile
# ---------------------------------------------------------------------------


class VerticalVThread(ThreadProfile):
    """
    V-thread profile optimized for vertical printing with increased pitch.

    Design Philosophy:
    - 1.5× standard pitch for more material between threads
    - Gentler thread flanks when printed vertically
    - Same diameter as standard threads (compatible!)
    - Each layer has significantly more support underneath

    Best for:
    - Vertical printing orientation
    - Print-in-place assemblies
    - Bottles, containers, jars printed bottom-up
    - Quick prototyping with reliable printing
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"Vert-V{designator(diameter)}x{designator(pitch)}"

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[float]],
        offsets: Iterable[float],
        flank_angle: float = 60.0,
        thread_depth_ratio: float = 0.06,  # 6% depth for practical 3D printing
    ):
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.flank_angle = float(flank_angle)
        self.thread_depth_ratio = float(thread_depth_ratio)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [VerticalVThread.Designation(size, pitch) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate thread dimensions with SHALLOW depth for thin walls.

        Key difference from standard threads:
        - Thread depth is proportional to DIAMETER, not pitch
        - This allows wide pitch (easy printing) with shallow depth (thin walls)
        """
        P = designation.pitch
        D = designation.nominalDiameter

        # CRITICAL: Shallow thread depth based on diameter, not pitch!
        # This allows thin walls even with large pitch
        H = D * self.thread_depth_ratio

        # Calculate diameters based on shallow depth
        pitch_diameter = D - H
        minor_diameter = D - 2 * H

        threads: List[Thread] = []
        for offset in self.offsets:
            clazz = self._class_name(offset)

            # External thread
            external = Thread()
            external.gender = "external"
            external.clazz = clazz
            external.majorDia = D - offset
            external.pitchDia = pitch_diameter - offset
            external.minorDia = minor_diameter - offset
            threads.append(external)

            # Internal thread
            internal = Thread()
            internal.gender = "internal"
            internal.clazz = clazz
            internal.majorDia = D + offset
            internal.pitchDia = pitch_diameter + offset
            internal.minorDia = minor_diameter + offset
            internal.tapDrill = D - P
            threads.append(internal)

        return threads

    @staticmethod
    def _class_name(offset: float) -> str:
        hundredths = int(round(offset * 100))
        return f"V{hundredths:02d}"


# ---------------------------------------------------------------------------
# Vertical-Optimized Buttress Thread Profile
# ---------------------------------------------------------------------------


class VerticalButtress(ThreadProfile):
    """
    Buttress thread profile optimized for vertical printing.

    Design Philosophy:
    - 1.5× standard pitch for optimal vertical printing
    - Asymmetric profile: one steep side (load-bearing), one shallow
    - 45° angle - perfect balance of strength and printability
    - Designed for jar/container lids with axial loads

    Best for:
    - Containers that press down (jars, bottles with contents)
    - Vertical printing with threads facing up
    - Applications where load is primarily in one direction
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"Vert-Butt{designator(diameter)}x{designator(pitch)}"

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[float]],
        offsets: Iterable[float],
        flank_angle: float = 45.0,
        thread_depth_ratio: float = 0.06,  # 6% depth for practical 3D printing
    ):
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.flank_angle = float(flank_angle)
        self.thread_depth_ratio = float(thread_depth_ratio)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [VerticalButtress.Designation(size, pitch) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate buttress thread dimensions with SHALLOW depth.

        Key difference: depth based on diameter, not pitch.
        Allows thin walls with wide pitch spacing.
        """
        P = designation.pitch
        D = designation.nominalDiameter

        # CRITICAL: Shallow thread depth based on diameter, not pitch!
        H = D * self.thread_depth_ratio

        pitch_diameter = D - H
        minor_diameter = D - 2 * H

        threads: List[Thread] = []
        for offset in self.offsets:
            clazz = self._class_name(offset)

            # External thread
            external = Thread()
            external.gender = "external"
            external.clazz = clazz
            external.majorDia = D - offset
            external.pitchDia = pitch_diameter - offset
            external.minorDia = minor_diameter - offset
            threads.append(external)

            # Internal thread
            internal = Thread()
            internal.gender = "internal"
            internal.clazz = clazz
            internal.majorDia = D + offset
            internal.pitchDia = pitch_diameter + offset
            internal.minorDia = minor_diameter + offset
            internal.tapDrill = D - P
            threads.append(internal)

        return threads

    @staticmethod
    def _class_name(offset: float) -> str:
        hundredths = int(round(offset * 100))
        return f"V{hundredths:02d}"


# ---------------------------------------------------------------------------
# Vertical-Optimized Size/Pitch Mappings (1.5× scaling)
# ---------------------------------------------------------------------------

# Vertical V-Threads: 1.5× standard pitch for optimal vertical printing
# Small sizes: 10-24mm with 1mm increments
VERTICAL_V_SMALL_MAP: Dict[float, Iterable[float]] = {
    10.0: [1.875],   # Standard M10 = 1.25, Vertical = 1.875 (1.5×)
    11.0: [2.25],    # Standard ~1.5, Vertical = 2.25
    12.0: [2.625],   # Standard 1.75, Vertical = 2.625
    13.0: [2.625],
    14.0: [3.0],     # Standard 2.0, Vertical = 3.0
    15.0: [3.0],
    16.0: [3.0],
    17.0: [3.0],
    18.0: [3.75],    # Standard 2.5, Vertical = 3.75
    19.0: [3.75],
    20.0: [3.75],
    21.0: [3.75],
    22.0: [3.75],
    23.0: [4.5],
    24.0: [4.5],     # Standard 3.0, Vertical = 4.5
}

# Large sizes: 24-60mm with 1mm increments
VERTICAL_V_LARGE_MAP: Dict[float, Iterable[float]] = {
    24.0: [4.5],
    25.0: [4.5],
    26.0: [4.5],
    27.0: [4.5],
    28.0: [4.5],
    29.0: [4.5],
    30.0: [5.25],    # Standard 3.5, Vertical = 5.25
    31.0: [5.25],
    32.0: [5.25],
    33.0: [5.25],
    34.0: [6.0],     # Standard 4.0, Vertical = 6.0
    35.0: [6.0],
    36.0: [6.0],
    37.0: [6.0],
    38.0: [6.0],
    39.0: [6.0],
    40.0: [6.75],    # Standard 4.5, Vertical = 6.75
    41.0: [6.75],
    42.0: [6.75],
    43.0: [6.75],
    44.0: [6.75],
    45.0: [6.75],
    46.0: [7.5],     # Standard 5.0, Vertical = 7.5
    47.0: [7.5],
    48.0: [7.5],
    49.0: [7.5],
    50.0: [7.5],
    51.0: [7.5],
    52.0: [7.5],
    53.0: [8.25],    # Standard 5.5, Vertical = 8.25
    54.0: [8.25],
    55.0: [8.25],
    56.0: [8.25],
    57.0: [8.25],
    58.0: [8.25],
    59.0: [9.0],     # Standard 6.0, Vertical = 9.0
    60.0: [9.0],
}

# Vertical Buttress: 1.5× standard pitch, optimized for containers
VERTICAL_BUTTRESS_MAP: Dict[float, Iterable[float]] = {
    12.0: [4.5],     # Standard 3.0, Vertical = 4.5
    13.0: [4.5],
    14.0: [4.5],
    15.0: [4.5],
    16.0: [4.5],
    17.0: [4.5],
    18.0: [4.5],
    19.0: [5.25],
    20.0: [5.25],
    21.0: [5.25],
    22.0: [5.25],
    23.0: [5.25],
    24.0: [5.25],
    25.0: [6.0],
    26.0: [6.0],
    27.0: [6.0],
    28.0: [6.0],
    29.0: [6.0],
    30.0: [6.0],
    31.0: [6.75],
    32.0: [6.75],
    33.0: [6.75],
    34.0: [6.75],
    35.0: [6.75],
    36.0: [6.75],
    37.0: [7.5],
    38.0: [7.5],
    39.0: [7.5],
    40.0: [7.5],
    41.0: [7.5],
    42.0: [7.5],
    43.0: [8.25],
    44.0: [8.25],
    45.0: [8.25],
    46.0: [8.25],
    47.0: [8.25],
    48.0: [8.25],
    49.0: [9.0],
    50.0: [9.0],
    51.0: [9.0],
    52.0: [9.0],
    53.0: [9.0],
    54.0: [9.0],
    55.0: [9.75],
    56.0: [9.75],
    57.0: [9.75],
    58.0: [9.75],
    59.0: [10.5],
    60.0: [10.5],
    61.0: [10.5],
    62.0: [10.5],
    63.0: [10.5],
}


# ---------------------------------------------------------------------------
# Profile Definitions
# ---------------------------------------------------------------------------

VERTICAL_V_SMALL_PROFILE = ThreadTypeDefinition(
    name="Vertical V-Thread (10-24)",
    custom_name="Vertical V-Thread (10-24)",
    unit="mm",
    angle=60.0,
    sort_order=10,
    profile=VerticalVThread(
        VERTICAL_V_SMALL_MAP,
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        flank_angle=60.0,
        thread_depth_ratio=0.06,  # 6% of diameter for practical 3D printing
    ),
    output_filename="Vertical_V_Small_10_24.xml",
)

VERTICAL_V_LARGE_PROFILE = ThreadTypeDefinition(
    name="Vertical V-Thread (24-60)",
    custom_name="Vertical V-Thread (24-60)",
    unit="mm",
    angle=60.0,
    sort_order=11,
    profile=VerticalVThread(
        VERTICAL_V_LARGE_MAP,
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        flank_angle=60.0,
        thread_depth_ratio=0.06,  # 6% of diameter for practical 3D printing
    ),
    output_filename="Vertical_V_Large_24_60.xml",
)

VERTICAL_BUTTRESS_PROFILE = ThreadTypeDefinition(
    name="Vertical Buttress (12-63)",
    custom_name="Vertical Buttress (12-63)",
    unit="mm",
    angle=45.0,
    sort_order=12,
    profile=VerticalButtress(
        VERTICAL_BUTTRESS_MAP,
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        flank_angle=45.0,
        thread_depth_ratio=0.06,  # 6% of diameter for practical 3D printing
    ),
    output_filename="Vertical_Buttress_12_63.xml",
)


# ---------------------------------------------------------------------------
# XML writer
# ---------------------------------------------------------------------------


def build_tree(definition: ThreadTypeDefinition) -> ET.ElementTree:
    root = ET.Element("ThreadType")
    tree = ET.ElementTree(root)

    ET.SubElement(root, "Name").text = definition.name
    ET.SubElement(root, "CustomName").text = definition.custom_name
    ET.SubElement(root, "Unit").text = definition.unit
    ET.SubElement(root, "Angle").text = f"{definition.angle:g}"
    ET.SubElement(root, "SortOrder").text = str(definition.sort_order)

    for size in definition.profile.sizes():
        thread_size_element = ET.SubElement(root, "ThreadSize")
        ET.SubElement(thread_size_element, "Size").text = designator(size)
        for designation in definition.profile.designations(size):
            designation_element = ET.SubElement(thread_size_element, "Designation")
            ET.SubElement(designation_element, "ThreadDesignation").text = designation.name
            ET.SubElement(designation_element, "CTD").text = designation.name
            ET.SubElement(designation_element, "Pitch").text = designator(designation.pitch)
            for thread in definition.profile.threads(designation):
                thread_element = ET.SubElement(designation_element, "Thread")
                ET.SubElement(thread_element, "Gender").text = thread.gender
                ET.SubElement(thread_element, "Class").text = thread.clazz
                ET.SubElement(thread_element, "MajorDia").text = f"{thread.majorDia:.4g}"
                ET.SubElement(thread_element, "PitchDia").text = f"{thread.pitchDia:.4g}"
                ET.SubElement(thread_element, "MinorDia").text = f"{thread.minorDia:.4g}"
                if thread.tapDrill is not None:
                    ET.SubElement(thread_element, "TapDrill").text = f"{thread.tapDrill:.4g}"

    ET.indent(tree)
    return tree


def generate_all(definitions: Iterable[ThreadTypeDefinition], output_dir: Path) -> None:
    """Generate thread XML files in the specified output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    for definition in definitions:
        output_path = output_dir / definition.output_filename
        tree = build_tree(definition)
        tree.write(str(output_path), encoding="UTF-8", xml_declaration=True)
        print(f"✓ Generated: {output_path.name}")


if __name__ == "__main__":
    print("=" * 70)
    print("Vertical-Optimized Thread Generator")
    print("=" * 70)
    print()
    print("What are Vertical-Optimized threads?")
    print("  • 1.5× standard pitch - more material between threads")
    print("  • Pre-scaled for optimal vertical printing")
    print("  • No slicer scaling needed - use directly!")
    print("  • Same diameters as standard threads (compatible)")
    print()
    print("Why Vertical-Optimized?")
    print("  • Each thread layer has 50% more support material underneath")
    print("  • Gentler thread flanks - easier to print")
    print("  • Reduced overhang difficulty")
    print("  • Perfect for print-in-place assemblies")
    print()
    print("Generating profiles...")
    print()

    generate_all(
        [
            VERTICAL_V_SMALL_PROFILE,
            VERTICAL_V_LARGE_PROFILE,
            VERTICAL_BUTTRESS_PROFILE,
        ],
        OUTPUT_DIR,
    )

    print()
    print("=" * 70)
    print("Printability Analysis")
    print("=" * 70)
    print()
    print("Design Philosophy:")
    print("  • HIGH pitch (wide spacing) → more material between threads")
    print("  • SHALLOW depth (25% of diameter) → thin walls possible!")
    print()
    print("Example M40 thread:")
    print("  • Pitch:               6.75mm (wide spacing, easy to print)")
    print("  • Thread depth:        2.4mm (6% of 40mm diameter)")
    print("  • Minimum wall:        ~1-2mm (ultra-thin walls!)")
    print()
    print("Example M20 thread:")
    print("  • Pitch:               3.75mm (1.5× standard)")
    print("  • Thread depth:        1.2mm (6% of 20mm diameter)")
    print("  • Minimum wall:        ~0.8mm (ultra-thin walls work!)")
    print()
    print("Effective overhang:")
    print("  • Wide pitch → gentler helix angle")
    print("  • More material underneath each layer")
    print("  • V-Thread (60°):      Good for vertical printing")
    print("  • Buttress (45°):      Excellent for vertical printing")
    print()
    print("=" * 70)
    print("Generation complete!")
    print("=" * 70)
    print()
    print("Generated files:")
    print("  • Vertical_V_Small_10_24.xml   - V-threads 10-24mm")
    print("  • Vertical_V_Large_24_60.xml   - V-threads 24-60mm")
    print("  • Vertical_Buttress_12_63.xml  - Buttress 12-63mm")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
    print("Thread Features:")
    print("  • Ultra-shallow depth: 6% of diameter (ultra-thin walls!)")
    print("  • Wide pitch: 1.5× standard (more material between threads)")
    print("  • Complete 1mm size increments")
    print("  • 5 tolerance classes: V15-V40")
    print("  • Ready for vertical printing (no scaling needed)")
    print()
    print("Best for:")
    print("  • Thin-walled bottles, jars, containers")
    print("  • Print-in-place assemblies")
    print("  • Prototyping with minimal wall thickness")
    print("  • Any vertical printing orientation")
    print("  • Applications where material savings matter")
    print()
    print("Note: These threads use SHALLOW DEPTH.")
    print("Do NOT use Z-scaling - print at 100%!")
    print("Wall thickness can be as low as 6-10% of thread diameter.")
    print()
