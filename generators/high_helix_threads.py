import math
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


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
# High-Helix ACME-Style Thread Profile for Vertical Printing
# ---------------------------------------------------------------------------


class HighHelixACME(ThreadProfile):
    """
    High-helix ACME-style thread optimized for vertical printing.

    Design Goals:
    - HIGH helix angle (60-70°) for easy vertical printing
    - SHALLOW depth for thin walls (20-25% of diameter)
    - FLAT tops/bottoms (ACME style) for better layer adhesion
    - Multi-start design (5-10 starts) for steep helix

    Key Innovation:
    Using multi-start threads to achieve high helix angles without
    insane pitch values. A 6-start M20 thread with 2mm pitch gives:
    - Lead = 12mm (2mm × 6 starts)
    - Helix angle = arctan(12/(π×20)) ≈ 10.5° (still too low!)

    To get 60° helix angle on M20:
    - Need: Lead = π × D × tan(60°) = π × 20 × 1.732 ≈ 109mm
    - With 2mm pitch: 109/2 = 55 starts (impractical!)

    COMPROMISE: Target 30-45° helix angle
    - M20 with 15-start × 2mm = 30mm lead = 26° helix ✓
    - M40 with 20-start × 2mm = 40mm lead = 18° helix
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float, starts: int = 10):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.starts = int(starts)
            self.lead = self.pitch * self.starts

            # Calculate actual helix angle
            pitch_dia = diameter - (diameter * 0.05)  # Approximate
            self.helix_angle = math.degrees(
                math.atan(self.lead / (math.pi * pitch_dia))
            )

            self.name = (
                f"HighHelix-{designator(diameter)}x{designator(self.lead)}"
                f"P{designator(self.pitch)}-{self.starts}S"
            )

    def __init__(
        self,
        size_pitch_starts_map: Dict[float, Iterable[Tuple[float, int]]],
        offsets: Iterable[float],
        thread_depth_ratio: float = 0.05,  # 5% depth for practical 3D printing
    ):
        self.map = {}
        for size, pitch_starts_list in size_pitch_starts_map.items():
            self.map[float(size)] = [
                (float(p), int(s)) for p, s in pitch_starts_list
            ]
        self.offsets = [float(offset) for offset in offsets]
        self.thread_depth_ratio = float(thread_depth_ratio)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [
            HighHelixACME.Designation(size, pitch, starts)
            for pitch, starts in self.map[size]
        ]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate ACME-style thread dimensions.

        Key features:
        - Ultra-shallow depth (5% of diameter) for ultra-thin walls
        - Geometry uses PITCH for calculations (not lead)
        - Lead only affects helix angle (XML <Pitch> element)
        """
        D = designation.nominalDiameter

        # Shallow thread depth for thin walls
        H = D * self.thread_depth_ratio

        # ACME-style: symmetrical depth distribution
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
            internal.tapDrill = D - designation.pitch  # Based on pitch, not lead
            threads.append(internal)

        return threads

    @staticmethod
    def _class_name(offset: float) -> str:
        hundredths = int(round(offset * 100))
        return f"H{hundredths:02d}"


# ---------------------------------------------------------------------------
# High-Helix Thread Mappings
# ---------------------------------------------------------------------------

# Strategy: Use multi-start to maximize helix angle
# Target: 20-30° helix angle (best we can achieve practically)

HIGH_HELIX_MAP: Dict[float, Iterable[Tuple[float, int]]] = {
    # Small sizes: 12-24mm
    # Format: (pitch, starts)
    12.0: [(1.5, 12)],  # Lead=18mm, helix≈27°
    13.0: [(1.5, 12)],
    14.0: [(1.5, 12)],
    15.0: [(1.5, 13)],  # Lead=19.5mm, helix≈25°
    16.0: [(1.5, 13)],
    17.0: [(1.5, 14)],  # Lead=21mm, helix≈24°
    18.0: [(1.5, 14)],
    19.0: [(1.5, 15)],  # Lead=22.5mm, helix≈23°
    20.0: [(1.5, 15)],
    21.0: [(1.5, 16)],
    22.0: [(1.5, 16)],
    23.0: [(1.5, 17)],
    24.0: [(1.5, 17)],  # Lead=25.5mm, helix≈21°

    # Medium sizes: 25-42mm
    25.0: [(2.0, 15)],  # Lead=30mm, helix≈23°
    26.0: [(2.0, 15)],
    27.0: [(2.0, 16)],
    28.0: [(2.0, 16)],
    29.0: [(2.0, 17)],
    30.0: [(2.0, 17)],  # Lead=34mm, helix≈22°
    31.0: [(2.0, 18)],
    32.0: [(2.0, 18)],
    33.0: [(2.0, 19)],
    34.0: [(2.0, 19)],
    35.0: [(2.0, 20)],
    36.0: [(2.0, 20)],  # Lead=40mm, helix≈22°
    37.0: [(2.0, 21)],
    38.0: [(2.0, 21)],
    39.0: [(2.0, 22)],
    40.0: [(2.0, 22)],  # Lead=44mm, helix≈21°
    41.0: [(2.0, 23)],
    42.0: [(2.0, 23)],

    # Large sizes: 43-60mm
    43.0: [(2.5, 20)],  # Lead=50mm, helix≈23°
    44.0: [(2.5, 20)],
    45.0: [(2.5, 21)],
    46.0: [(2.5, 21)],
    47.0: [(2.5, 22)],
    48.0: [(2.5, 22)],  # Lead=55mm, helix≈22°
    49.0: [(2.5, 23)],
    50.0: [(2.5, 23)],
    51.0: [(2.5, 24)],
    52.0: [(2.5, 24)],
    53.0: [(2.5, 25)],
    54.0: [(2.5, 25)],
    55.0: [(2.5, 26)],
    56.0: [(2.5, 26)],
    57.0: [(2.5, 27)],
    58.0: [(2.5, 27)],
    59.0: [(2.5, 28)],
    60.0: [(2.5, 28)],  # Lead=70mm, helix≈23°
}


# Profile definition
HIGH_HELIX_PROFILE = ThreadTypeDefinition(
    name="High-Helix ACME (12-60)",
    custom_name="High-Helix ACME (12-60)",
    unit="mm",
    angle=29.0,  # ACME standard angle
    sort_order=20,
    profile=HighHelixACME(
        HIGH_HELIX_MAP,
        offsets=[0.20, 0.25, 0.30, 0.35, 0.40],
        thread_depth_ratio=0.05,  # 5% depth for practical 3D printing
    ),
    output_filename="HighHelix_ACME_12_60.xml",
)


# ---------------------------------------------------------------------------
# XML writer (with multi-start workaround)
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

            # CRITICAL: Use LEAD for <Pitch> element (Fusion 360 multi-start workaround)
            ET.SubElement(designation_element, "Pitch").text = designator(designation.lead)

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
    print("High-Helix ACME Thread Generator")
    print("=" * 70)
    print()
    print("Design Philosophy:")
    print("  • MAXIMIZE helix angle for vertical printing")
    print("  • MINIMIZE thread depth for thin walls")
    print("  • Multi-start design (12-28 starts)")
    print("  • ACME-style profile (29° angle, flat top/bottom)")
    print()
    print("Why High Helix Matters:")
    print("  When printing VERTICALLY (threads facing up):")
    print("  • Low helix (2-7°) = thread wraps almost vertical = severe overhang!")
    print("  • High helix (20-30°) = thread spirals steeply = gradual slope!")
    print()
    print("The Math:")
    print("  Helix angle = arctan(Lead / (π × Diameter))")
    print("  • Standard M20×2.5: helix = 2.3° (almost vertical, bad!)")
    print("  • High-Helix M20: 15-start × 1.5mm = 22.5mm lead = 21° helix ✓")
    print()
    print("Generating profiles...")
    print()

    generate_all([HIGH_HELIX_PROFILE], OUTPUT_DIR)

    print()
    print("=" * 70)
    print("Helix Angle Analysis")
    print("=" * 70)
    print()

    # Calculate sample helix angles
    examples = [
        (12.0, 1.5, 12),  # M12
        (20.0, 1.5, 15),  # M20
        (30.0, 2.0, 17),  # M30
        (40.0, 2.0, 22),  # M40
        (60.0, 2.5, 28),  # M60
    ]

    print("Sample Helix Angles:")
    for dia, pitch, starts in examples:
        lead = pitch * starts
        pitch_dia = dia - (dia * 0.05)
        helix = math.degrees(math.atan(lead / (math.pi * pitch_dia)))
        print(f"  M{int(dia)}: {starts}-start × {pitch}mm = {lead}mm lead → {helix:.1f}° helix")

    print()
    print("Target achieved: 20-27° helix angles!")
    print("This is the best achievable with practical number of starts.")
    print()
    print("=" * 70)
    print("Generation complete!")
    print("=" * 70)
    print()
    print("Generated file:")
    print("  • HighHelix_ACME_12_60.xml - High-helix ACME 12-60mm")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
    print("Thread Features:")
    print("  • Helix angles: 20-27° (best practical for vertical printing)")
    print("  • Thread depth: 5% of diameter (ultra-thin walls!)")
    print("  • Multi-start: 12-28 starts depending on size")
    print("  • ACME profile: 29° angle, flat-topped")
    print("  • 5 tolerance classes: H20-H40")
    print()
    print("Wall Thickness:")
    print("  • M20: 1.0mm depth, ~0.5mm walls possible")
    print("  • M40: 2.0mm depth, ~1mm walls possible")
    print("  • M60: 3.0mm depth, ~1.5mm walls possible")
    print()
    print("Best for:")
    print("  • VERTICAL printing orientation (threads up)")
    print("  • Thin-walled containers, bottles")
    print("  • Print-in-place assemblies")
    print("  • Applications where helix angle is critical")
    print()
    print("IMPORTANT:")
    print("  • These are multi-start threads (continuous spirals)")
    print("  • Thread depth shallow for thin walls")
    print("  • Optimized for VERTICAL printing without supports")
    print("  • 20-27° helix angle is best achievable practically")
    print()
