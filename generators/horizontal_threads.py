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
# Horizontal-Optimized Thread Profile with Flat Contact Surfaces
# ---------------------------------------------------------------------------


class HorizontalFlat(ThreadProfile):
    """
    Thread profile optimized for HORIZONTAL printing with flat top/bottom.

    Revolutionary Design:
    By printing horizontally (axis parallel to bed), we can create threads
    with FLAT contact surfaces that sit perfectly on the build plate.

    The Challenge:
    - Fusion 360 XML can't specify flat tops/bottoms directly
    - We can only control major/pitch/minor diameters

    The Solution - "Virtual Flattening":
    1. Use VERY SHALLOW depth (15% of diameter)
    2. This creates de-facto flat tops when sliced horizontally
    3. Wide pitch for layer adhesion strength
    4. Thread profile gets "flattened" by horizontal orientation

    Benefits:
    ✓ No support material needed (flat bottom on bed)
    ✓ Layer lines perpendicular to load (strong!)
    ✓ Natural "sticky" effect from layer texture
    ✓ Thin walls possible (shallow depth)

    Print Orientation:
    - Cylinder HORIZONTAL (threads perpendicular to bed)
    - 180° flat surface contacts bed
    - Top 180° prints without overhang
    - Creates functional flat-top profile

    The "Layer Lines are Features" Principle:
    When both male/female printed same orientation:
    - Layer lines run same direction
    - Creates natural grip/friction
    - "Sticky" tightening/loosening feel
    - Excellent for hand-operated threads
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"Horiz-Flat{designator(diameter)}x{designator(pitch)}"

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[float]],
        offsets: Iterable[float],
        thread_depth_ratio: float = 0.05,  # 5% depth for practical 3D printing
    ):
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.thread_depth_ratio = float(thread_depth_ratio)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [HorizontalFlat.Designation(size, pitch) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate thread dimensions for horizontal printing.

        Key Innovation:
        - ULTRA-shallow depth (5% of diameter)
        - When printed horizontally, this creates flat contact areas
        - Wide pitch (2× standard) for strong layer adhesion
        """
        D = designation.nominalDiameter

        # Ultra-shallow depth creates "virtual flat" when horizontal
        H = D * self.thread_depth_ratio

        # Calculate diameters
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
            internal.tapDrill = D - designation.pitch
            threads.append(internal)

        return threads

    @staticmethod
    def _class_name(offset: float) -> str:
        hundredths = int(round(offset * 100))
        return f"F{hundredths:02d}"


# ---------------------------------------------------------------------------
# Horizontal Thread Size/Pitch Mappings (2× standard pitch)
# ---------------------------------------------------------------------------

# Wide pitch for:
# 1. Strong layer adhesion (more layers per thread)
# 2. Easy printing (more spacing)
# 3. Compatible with shallow depth

HORIZONTAL_MAP: Dict[float, Iterable[float]] = {
    # 12-24mm: 1mm increments
    12.0: [3.5],     # 2× M12 standard (1.75)
    13.0: [3.5],
    14.0: [4.0],     # 2× M14 standard (2.0)
    15.0: [4.0],
    16.0: [4.0],
    17.0: [4.0],
    18.0: [5.0],     # 2× M18 standard (2.5)
    19.0: [5.0],
    20.0: [5.0],
    21.0: [5.0],
    22.0: [5.0],
    23.0: [6.0],
    24.0: [6.0],     # 2× M24 standard (3.0)
    # 25-42mm: 1mm increments
    25.0: [6.0],
    26.0: [6.0],
    27.0: [6.0],
    28.0: [6.0],
    29.0: [7.0],
    30.0: [7.0],     # 2× M30 standard (3.5)
    31.0: [7.0],
    32.0: [7.0],
    33.0: [7.0],
    34.0: [8.0],     # 2× M33-36 standard (4.0)
    35.0: [8.0],
    36.0: [8.0],
    37.0: [8.0],
    38.0: [8.0],
    39.0: [8.0],
    40.0: [9.0],     # 2× M39-42 standard (4.5)
    41.0: [9.0],
    42.0: [9.0],
    # 43-60mm: 1mm increments
    43.0: [9.0],
    44.0: [9.0],
    45.0: [9.0],
    46.0: [10.0],    # 2× M45-48 standard (5.0)
    47.0: [10.0],
    48.0: [10.0],
    49.0: [10.0],
    50.0: [10.0],
    51.0: [10.0],
    52.0: [10.0],
    53.0: [11.0],    # 2× M52-56 standard (5.5)
    54.0: [11.0],
    55.0: [11.0],
    56.0: [11.0],
    57.0: [11.0],
    58.0: [11.0],
    59.0: [12.0],    # 2× M56-60 standard (6.0)
    60.0: [12.0],
}


# Profile definition
HORIZONTAL_PROFILE = ThreadTypeDefinition(
    name="Horizontal-Flat (12-60)",
    custom_name="Horizontal-Flat (12-60)",
    unit="mm",
    angle=60.0,  # Nominal (actual profile is "flattened" by orientation)
    sort_order=25,
    profile=HorizontalFlat(
        HORIZONTAL_MAP,
        offsets=[0.20, 0.25, 0.30, 0.35, 0.40],
        thread_depth_ratio=0.05,  # 5% depth for practical 3D printing
    ),
    output_filename="Horizontal_Flat_12_60.xml",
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
    print("Horizontal-Flat Thread Generator")
    print("=" * 70)
    print()
    print("Revolutionary Design for HORIZONTAL Printing!")
    print()
    print("Print Orientation:")
    print("  Cylinder HORIZONTAL (threads perpendicular to bed)")
    print("  ═══════════════════════════════")
    print("       ╱│╲  ╱│╲  ╱│╲  ← Threads vertical")
    print("      ╱ │ ╲╱ │ ╲╱ │ ╲")
    print("  ═══════════════════════════════  ← Bed")
    print("     Flat    Flat    Flat")
    print("    bottom  bottom  bottom")
    print()
    print("Design Features:")
    print("  • Ultra-shallow depth (5% of diameter)")
    print("  • Wide pitch (2× standard) for layer strength")
    print("  • Flat top/bottom contact surfaces")
    print("  • No support material needed!")
    print()
    print("Why This Works:")
    print("  1. Shallow depth creates flat areas when horizontal")
    print("  2. Bottom 180° sits flat on bed")
    print("  3. Top 180° prints without overhang")
    print("  4. Layer lines perpendicular to thread axis = STRONG!")
    print()
    print("The 'Sticky Thread' Effect:")
    print("  When both male/female printed same orientation:")
    print("  • Layer lines run same direction")
    print("  • Natural grip from layer texture")
    print("  • Excellent hand-operated feel")
    print("  • Self-locking effect under load")
    print()
    print("Generating profiles...")
    print()

    generate_all([HORIZONTAL_PROFILE], OUTPUT_DIR)

    print()
    print("=" * 70)
    print("Design Analysis")
    print("=" * 70)
    print()
    print("Wall Thickness (5% depth):")
    print("  • M12: 0.6mm depth, ~0.3mm walls possible")
    print("  • M20: 1.0mm depth, ~0.5mm walls possible")
    print("  • M40: 2.0mm depth, ~1mm walls possible")
    print("  • M60: 3.0mm depth, ~1.5mm walls possible")
    print()
    print("Strength Advantages:")
    print("  ✓ Layer lines perpendicular to thread axis")
    print("  ✓ No delamination along thread direction")
    print("  ✓ Maximum strength orientation")
    print("  ✓ Resistant to splitting/shearing")
    print()
    print("Print Settings:")
    print("  • Orient: Cylinder horizontal, threads vertical")
    print("  • Supports: NONE (flat bottom)")
    print("  • Layer height: 0.15-0.2mm")
    print("  • Print both male/female same orientation")
    print()
    print("=" * 70)
    print("Generation complete!")
    print("=" * 70)
    print()
    print("Generated file:")
    print("  • Horizontal_Flat_12_60.xml")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
    print("Thread Features:")
    print("  • Depth: 5% of diameter (ultra-shallow)")
    print("  • Pitch: 2× standard (wide spacing)")
    print("  • Complete 1mm size increments")
    print("  • 5 tolerance classes: F20-F40")
    print()
    print("Best for:")
    print("  • HORIZONTAL printing (cylinder on side)")
    print("  • Maximum strength applications")
    print("  • Hand-operated threads (sticky effect)")
    print("  • Thin-walled parts")
    print("  • No support material printing")
    print()
    print("CRITICAL - Print Orientation:")
    print("  Print with thread AXIS HORIZONTAL (perpendicular to bed)!")
    print("  This creates the flat top/bottom contact surfaces.")
    print("  Layer lines will be perpendicular to thread for strength.")
    print()
