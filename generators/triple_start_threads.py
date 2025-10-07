import math
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


# ---------------------------------------------------------------------------
# Output directory configuration
# ---------------------------------------------------------------------------

# Output XMLs to the ../output directory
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
# Multi-start (Triple-start) Thread Profile
# ---------------------------------------------------------------------------


class MultiStartMetric(ThreadProfile):
    """
    Multi-start thread profile for fast linear motion applications.

    Design Features:
    - Multiple parallel threads starting at equal angular intervals
    - Lead = Pitch × Number of Starts
    - Faster linear travel per revolution
    - Larger helix angles but still printable

    Critical Implementation Notes:

    1. FUSION 360 WORKAROUND:
       - Fusion 360's <Pitch> element must be set to the LEAD value
       - Thread geometry calculations use the geometric PITCH value
       - This is a workaround for Fusion 360's lack of native multi-start support

    2. VISUAL APPEARANCE IN FUSION 360:
       - Threads will appear simplified/sharp in Fusion 360 CAD view
       - This is NORMAL - Fusion's XML format only controls diameters
       - Cannot specify rounded profile shape or cross-section details
       - FDM printing naturally rounds the profile (nozzle + material flow)
       - Printed threads will have rounded profiles automatically

    3. CONTINUOUS SPIRALS (Expected Behavior):
       - Multi-start threads are continuous helical spirals
       - No stopping/starting points - this is CORRECT
       - All thread starts spiral continuously along the entire length
       - Each start is offset by 360°/starts (120° for triple-start)
       - Thread engages immediately and smoothly

    4. SEGMENTED/INTERRUPTED THREADS NOT POSSIBLE VIA XML:
       - Fusion 360 XML cannot create stop/start interruptions
       - XML only defines geometry, not spatial distribution
       - Thread feature always creates continuous spirals
       - For segmented threads: Apply this XML, then manually edit in Fusion
       - See: docs/SEGMENTED_THREADS_LIMITATION.md (why it's impossible)
       - See: docs/MANUAL_SEGMENTED_THREADS_TUTORIAL.md (how to create manually)

    Applications:
    - Quick-action bottle/jar closures (1-2 turn open/close)
    - Lead screws for rapid linear motion
    - Valve stems requiring fast adjustment
    """

    class Designation:
        def __init__(self, diameter: float, pitch: float, starts: int = 3):
            """
            Initialize multi-start thread designation.

            Args:
                diameter: Nominal thread diameter (mm)
                pitch: Geometric pitch - distance between adjacent threads (mm)
                starts: Number of thread starts (default: 3 for triple-start)
            """
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)  # Geometric pitch
            self.starts = int(starts)
            self.lead = self.pitch * self.starts  # Lead = axial advance per revolution

            # ISO notation: M[D] × Ph[Lead]P[Pitch] (starts)
            # Example: M20 × Ph6.0P2.0 (3-start)
            self.name = (
                f"M{designator(self.nominalDiameter)} × "
                f"Ph{designator(self.lead)}P{designator(self.pitch)} "
                f"({self.starts}-start)"
            )

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[Tuple[float, int]]],
        offsets: Iterable[float],
        flank_angle: float = 60.0,
    ):
        """
        Initialize multi-start thread profile.

        Args:
            size_pitch_map: Dict mapping diameters to list of (pitch, starts) tuples
                           Example: {20.0: [(2.0, 3), (1.5, 2)]}
            offsets: List of tolerance offsets in mm (e.g., [0.15, 0.20, 0.25])
            flank_angle: Thread flank angle in degrees (default: 60° for metric)
        """
        self.map = {}
        for size, pitch_starts in size_pitch_map.items():
            self.map[float(size)] = sorted(
                [(float(p), int(s)) for p, s in pitch_starts],
                key=lambda x: x[0] * x[1]  # Sort by lead
            )

        self.offsets = [float(offset) for offset in offsets]
        self.flank_angle = float(flank_angle)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [
            MultiStartMetric.Designation(size, pitch, starts)
            for pitch, starts in self.map[size]
        ]

    def threads(self, designation: Designation) -> List[Thread]:
        """
        Calculate thread dimensions for multi-start threads.

        CRITICAL:
        - Use PITCH (not lead) for geometry calculations (H, diameters)
        - The lead is only used in the XML <Pitch> element as a workaround

        Thread geometry (60° V-thread):
        - Thread height: H = Pitch / (2 × tan(30°)) ≈ 0.866 × Pitch
        - Pitch diameter: D_pitch = D_major - (3/8) × H
        - Minor diameter: D_minor = D_major - (5/8) × H
        - Helix angle: tan(θ) = Lead / (π × D_pitch)
        """
        P = designation.pitch  # Use geometric pitch for calculations
        half_angle_rad = math.radians(self.flank_angle / 2)

        # Calculate thread height using PITCH
        H = (1 / math.tan(half_angle_rad)) * (P / 2)

        D = designation.nominalDiameter

        # Calculate diameters using standard metric thread formulas
        # These use PITCH, not lead
        pitch_diameter = D - 2 * 3 * H / 8
        minor_diameter = D - 2 * 5 * H / 8

        # NOTE: Helix angle for triple-start is typically 6-8° from horizontal
        # This is almost vertical, which creates overhang challenges when printing
        # vertically. For better vertical printing, see high_helix_threads.py
        # which uses 12-28 starts to achieve 20-30° helix angles.

        threads: List[Thread] = []
        for offset in self.offsets:
            clazz = self._class_name(offset)

            # External thread (male)
            external = Thread()
            external.gender = "external"
            external.clazz = clazz
            external.majorDia = D - offset
            external.pitchDia = pitch_diameter - offset
            external.minorDia = minor_diameter - offset
            threads.append(external)

            # Internal thread (female)
            internal = Thread()
            internal.gender = "internal"
            internal.clazz = clazz
            internal.majorDia = D + offset
            internal.pitchDia = pitch_diameter + offset
            internal.minorDia = minor_diameter + offset
            internal.tapDrill = D - P  # Based on pitch, not lead
            threads.append(internal)

        return threads

    @staticmethod
    def _class_name(offset: float) -> str:
        """Generate tolerance class name from offset value."""
        hundredths = int(round(offset * 100))
        return f"C{hundredths:02d}"


# ---------------------------------------------------------------------------
# Triple-start thread size/pitch mappings
# ---------------------------------------------------------------------------

# Triple-start threads for quick-action closures and lead screws
# Format: diameter: [(pitch, starts), ...]
# Lead = Pitch × Starts (e.g., 2.0mm × 3 = 6.0mm lead)

TRIPLE_START_MAP: Dict[float, Iterable[Tuple[float, int]]] = {
    # 12-24mm: 1mm increments
    12.0: [(1.5, 3)],   # M12 × Ph4.5P1.5 (3-start)
    13.0: [(1.5, 3)],
    14.0: [(1.5, 3)],
    15.0: [(2.0, 3)],
    16.0: [(2.0, 3)],
    17.0: [(2.0, 3)],
    18.0: [(2.0, 3)],
    19.0: [(2.5, 3)],
    20.0: [(2.5, 3)],
    21.0: [(2.5, 3)],
    22.0: [(2.5, 3)],
    23.0: [(2.5, 3)],
    24.0: [(2.5, 3)],
    # 25-42mm: 1mm increments
    25.0: [(3.0, 3)],
    26.0: [(3.0, 3)],
    27.0: [(3.0, 3)],
    28.0: [(3.0, 3)],
    29.0: [(3.5, 3)],
    30.0: [(3.5, 3)],
    31.0: [(3.5, 3)],
    32.0: [(3.5, 3)],
    33.0: [(3.5, 3)],
    34.0: [(4.0, 3)],
    35.0: [(4.0, 3)],
    36.0: [(4.0, 3)],
    37.0: [(4.0, 3)],
    38.0: [(4.0, 3)],
    39.0: [(4.0, 3)],
    40.0: [(4.5, 3)],
    41.0: [(4.5, 3)],
    42.0: [(4.5, 3)],
    # 43-60mm: 1mm increments
    43.0: [(4.5, 3)],
    44.0: [(4.5, 3)],
    45.0: [(4.5, 3)],
    46.0: [(5.0, 3)],
    47.0: [(5.0, 3)],
    48.0: [(5.0, 3)],
    49.0: [(5.0, 3)],
    50.0: [(5.0, 3)],
    51.0: [(5.0, 3)],
    52.0: [(5.0, 3)],
    53.0: [(5.5, 3)],
    54.0: [(5.5, 3)],
    55.0: [(5.5, 3)],
    56.0: [(5.5, 3)],
    57.0: [(5.5, 3)],
    58.0: [(5.5, 3)],
    59.0: [(6.0, 3)],
    60.0: [(6.0, 3)],
}

# Profile definition
TRIPLE_START_PROFILE = ThreadTypeDefinition(
    name="3D-Printed Triple-Start (12-60)",
    custom_name="3D-Printed Triple-Start (12-60)",
    unit="mm",
    angle=60.0,  # V-thread angle
    sort_order=4,  # After traditional profiles
    profile=MultiStartMetric(
        TRIPLE_START_MAP,
        # Increased tolerances recommended for multi-start threads
        # Multiple thread starts accumulate positional errors
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        flank_angle=60.0,
    ),
    output_filename="Triple_Start_12_60.xml",
)


# ---------------------------------------------------------------------------
# XML writer (with multi-start workaround)
# ---------------------------------------------------------------------------


def build_tree(definition: ThreadTypeDefinition) -> ET.ElementTree:
    """
    Build XML tree for thread definition.

    CRITICAL for multi-start threads:
    The <Pitch> element is set to the LEAD value (not geometric pitch).
    This is a workaround because Fusion 360 doesn't natively support
    multi-start threads - it interprets <Pitch> as axial advance per revolution.
    """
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

            # CRITICAL: Use LEAD for <Pitch> element in multi-start threads
            if hasattr(designation, 'lead'):
                # Multi-start thread: use lead
                ET.SubElement(designation_element, "Pitch").text = designator(designation.lead)
            else:
                # Single-start thread: use pitch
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
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    for definition in definitions:
        output_path = output_dir / definition.output_filename
        tree = build_tree(definition)
        tree.write(str(output_path), encoding="UTF-8", xml_declaration=True)
        print(f"✓ Generated: {output_path.name}")


if __name__ == "__main__":
    print("=" * 70)
    print("Triple-Start Thread Generator for Fusion 360")
    print("=" * 70)
    print()
    print("Generating triple-start thread profiles...")
    print()
    print("What are triple-start threads?")
    print("  • 3 parallel threads starting 120° apart")
    print("  • Lead = 3 × Pitch (3× faster travel per revolution)")
    print("  • Perfect for quick-action closures and lead screws")
    print()

    generate_all([TRIPLE_START_PROFILE], OUTPUT_DIR)

    print()
    print("=" * 70)
    print("Helix Angle Analysis (Printability Check)")
    print("=" * 70)
    print()
    print("Sample helix angles for triple-start threads:")
    print()

    # Calculate some example helix angles
    examples = [
        (12.0, 1.5, 3),  # M12 × Ph4.5P1.5
        (20.0, 2.5, 3),  # M20 × Ph7.5P2.5
        (30.0, 3.5, 3),  # M30 × Ph10.5P3.5
        (60.0, 6.0, 3),  # M60 × Ph18.0P6.0
    ]

    for dia, pitch, starts in examples:
        lead = pitch * starts
        pitch_dia = dia - 0.649519 * pitch  # Approximate pitch diameter
        helix_angle = math.degrees(math.atan(lead / (math.pi * pitch_dia)))
        print(f"  M{int(dia)} × Ph{lead:g}P{pitch:g}: {helix_angle:.2f}° from horizontal")

    print()
    print("All helix angles < 10° from horizontal (excellent!)")
    print("Helix angle is NOT the printing problem - it's the thread flank.")
    print("Effective overhang ≈ 30° from vertical (half of 60° V-thread angle)")
    print()
    print("=" * 70)
    print("Generation complete!")
    print("=" * 70)
    print()
    print("Generated file:")
    print("  • Triple_Start_12_60.xml - Triple-start threads 12-60mm")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
    print("Thread Features:")
    print("  • Lead = 3 × Pitch (e.g., 2mm pitch → 6mm lead)")
    print("  • ISO notation: M[D] × Ph[Lead]P[Pitch] (3-start)")
    print("  • Example: M20 × Ph6.0P2.0 (3-start)")
    print("  • 5 tolerance classes: C15-C40")
    print("  • Helix angles: 4-9° from horizontal (very gradual spiral)")
    print("  • Effective overhang: ~30° from vertical (good for printing)")
    print()
    print("Applications:")
    print("  • Quick-action bottle/jar closures (1-2 turn operation)")
    print("  • Lead screws for rapid linear motion")
    print("  • Valve stems requiring fast adjustment")
    print("  • Any application needing fast travel per revolution")
    print()
    print("Print Recommendations:")
    print("  • Use C20 or C25 tolerance for starting tests")
    print("  • Layer height: 0.12-0.15mm for smooth helix")
    print("  • Slower speeds for accuracy (30-40mm/s)")
    print("  • Orient vertically for external threads")
    print("  • Consider Z-scaling 1.5× for easier printing (see docs)")
    print()
    print("IMPORTANT - Fusion 360 Workaround:")
    print("  Fusion 360 doesn't natively support multi-start threads.")
    print("  The <Pitch> element is set to LEAD (not geometric pitch).")
    print("  This makes Fusion display and apply the correct axial advance.")
    print()
