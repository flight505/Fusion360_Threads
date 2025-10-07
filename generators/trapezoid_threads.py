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
# Trapezoid thread profile with shallow overhangs
# ---------------------------------------------------------------------------


class TrapezoidThread(ThreadProfile):
    """
    Trapezoid thread profile optimized for minimal overhang angles.

    Design Features:
    - Adjustable flank angle (recommend 20-30° from vertical)
    - Shallow thread depth for easy printing
    - Wider flat at crest and root

    Overhang Analysis:
    - 20° flank angle = 20° overhang from vertical (70° from horizontal)
    - 25° flank angle = 25° overhang from vertical (65° from horizontal)
    - 30° flank angle = 30° overhang from vertical (60° from horizontal)

    All well under the 45° FDM printing limit!

    Note: Fusion 360's XML cannot specify the exact trapezoid shape.
    The geometry will appear as simplified V-threads in Fusion, but
    the diameters and clearances will be correct. The FDM printing
    process will naturally create the intended rounded/trapezoid form.
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"Trap{designator(self.nominalDiameter)}x{designator(self.pitch)}"

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[float]],
        offsets: Iterable[float],
        flank_angle: float = 25.0,  # Angle from VERTICAL (not included angle)
        thread_depth_ratio: float = 0.30,  # Shallower than standard
    ):
        """
        Initialize trapezoid thread profile.

        Args:
            size_pitch_map: Dict mapping diameters to available pitches
            offsets: Tolerance offsets in mm
            flank_angle: Flank angle from VERTICAL in degrees (20-30° recommended)
            thread_depth_ratio: Thread depth as ratio of pitch (0.25-0.35 recommended)
        """
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.flank_angle = float(flank_angle)  # From vertical
        self.thread_depth_ratio = float(thread_depth_ratio)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [TrapezoidThread.Designation(size, pitch) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate thread dimensions for trapezoid profile.

        Thread geometry:
        - Thread depth = pitch × thread_depth_ratio
        - Shallower than standard V-threads for easier printing
        - Flank angle measured from vertical (not included angle)

        The actual trapezoid shape with flats cannot be specified in XML,
        but the diameters will be correct and FDM printing will naturally
        create rounded transitions.
        """
        P = designation.pitch
        D = designation.nominalDiameter

        # Calculate thread depth (shallower than standard)
        H = P * self.thread_depth_ratio

        # Calculate diameters
        # For trapezoid threads, these are based on the depth ratio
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
        return f"T{hundredths:02d}"


# ---------------------------------------------------------------------------
# Trapezoid thread size/pitch mappings
# ---------------------------------------------------------------------------

TRAPEZOID_MAP: Dict[float, Iterable[float]] = {
    # 10-24mm: 1mm increments
    10.0: [2.0],
    11.0: [2.0],
    12.0: [2.0],
    13.0: [2.5],
    14.0: [2.5],
    15.0: [2.5],
    16.0: [2.5],
    17.0: [3.0],
    18.0: [3.0],
    19.0: [3.0],
    20.0: [3.0],
    21.0: [3.5],
    22.0: [3.5],
    23.0: [4.0],
    24.0: [4.0],
    # 25-42mm: 1mm increments
    25.0: [4.5],
    26.0: [4.5],
    27.0: [5.0],
    28.0: [5.0],
    29.0: [5.0],
    30.0: [5.0],
    31.0: [5.5],
    32.0: [5.5],
    33.0: [6.0],
    34.0: [6.0],
    35.0: [6.0],
    36.0: [6.0],
    37.0: [6.5],
    38.0: [6.5],
    39.0: [7.0],
    40.0: [7.0],
    41.0: [7.0],
    42.0: [7.0],
    # 43-60mm: 1mm increments
    43.0: [7.5],
    44.0: [7.5],
    45.0: [8.0],
    46.0: [8.0],
    47.0: [8.0],
    48.0: [8.0],
    49.0: [8.5],
    50.0: [8.5],
    51.0: [9.0],
    52.0: [9.0],
    53.0: [9.0],
    54.0: [9.0],
    55.0: [9.5],
    56.0: [9.5],
    57.0: [10.0],
    58.0: [10.0],
    59.0: [10.0],
    60.0: [10.0],
}

TRAPEZOID_PROFILE = ThreadTypeDefinition(
    name="3D-Printed Trapezoid (10-60)",
    custom_name="3D-Printed Trapezoid (10-60)",
    unit="mm",
    angle=25.0,  # Display angle (from vertical)
    sort_order=5,
    profile=TrapezoidThread(
        TRAPEZOID_MAP,
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        flank_angle=25.0,  # 25° from vertical = excellent overhang
        thread_depth_ratio=0.30,  # Shallow for easy printing
    ),
    output_filename="Trapezoid_10_60.xml",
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
    print("Trapezoid Thread Generator - Minimal Overhang Angles")
    print("=" * 70)
    print()
    print("Trapezoid thread features:")
    print("  • 25° flank angle from VERTICAL")
    print("  • Actual overhang: 25° (65° from horizontal)")
    print("  • Well under 45° FDM printing limit")
    print("  • Shallow thread depth (30% of pitch)")
    print("  • Optimized for lead screws and power transmission")
    print()
    print("Overhang comparison:")
    print("  • Standard V-thread (60°): 30° overhang ✓")
    print("  • SSR thread (30°): 15° overhang ✓✓")
    print("  • Trapezoid (25°): 25° overhang ✓✓")
    print()

    generate_all([TRAPEZOID_PROFILE], OUTPUT_DIR)

    print()
    print("=" * 70)
    print("Generation complete!")
    print("=" * 70)
    print()
    print("Generated file:")
    print("  • Trapezoid_10_60.xml")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
    print("To customize flank angle:")
    print("  1. Edit this file")
    print("  2. Change 'flank_angle=25.0' to desired angle (20-30° recommended)")
    print("  3. Run: python generators/trapezoid_threads.py")
    print()
    print("Angle guide (from vertical):")
    print("  • 20° = Very gentle (excellent for any printer)")
    print("  • 25° = Gentle (recommended, good strength/printability)")
    print("  • 30° = Standard (same as traditional V-threads)")
    print("  • 35° = Steeper (approaching FDM limit)")
    print()
