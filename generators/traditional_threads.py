import math
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List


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
# 60 degree V-thread profiles by size
# ---------------------------------------------------------------------------


class Metric3DPrintedBySize(ThreadProfile):
    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"M{designator(self.nominalDiameter)}x{designator(self.pitch)} (print)"

    def __init__(self, size_pitch_map: Dict[float, Iterable[float]], offsets: Iterable[float], flank_angle: float = 60.0):
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.flank_angle = float(flank_angle)

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [Metric3DPrintedBySize.Designation(size, pitch) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        P = designation.pitch
        half_angle_rad = math.radians(self.flank_angle / 2)
        H = (1 / math.tan(half_angle_rad)) * (P / 2)
        D = designation.nominalDiameter
        pitch_diameter = D - 2 * 3 * H / 8
        minor_diameter = D - 2 * 5 * H / 8

        threads: List[Thread] = []
        for offset in self.offsets:
            clazz = self._class_name(offset)

            external = Thread()
            external.gender = "external"
            external.clazz = clazz
            external.majorDia = D - offset
            external.pitchDia = pitch_diameter - offset
            external.minorDia = minor_diameter - offset
            threads.append(external)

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
        return f"C{hundredths:02d}"


SMALL_METRIC_MAP: Dict[float, Iterable[float]] = {
    2.0: [0.40],
    3.0: [0.50],
    4.0: [0.70],
    5.0: [0.80],
    6.0: [1.00],
    7.0: [1.00],
    8.0: [1.25],
    9.0: [1.25],
    10.0: [1.50],
    11.0: [1.50],
    12.0: [1.75],
}

LARGE_METRIC_MAP: Dict[float, Iterable[float]] = {
    12.0: [1.75],
    13.0: [1.75],
    14.0: [2.00],
    15.0: [2.00],
    16.0: [2.00],
    17.0: [2.00],
    18.0: [2.50],
    19.0: [2.50],
    20.0: [2.50],
    21.0: [2.50],
    22.0: [2.50],
    23.0: [2.50],
    24.0: [3.00],
    25.0: [3.00],
    26.0: [3.00],
    27.0: [3.00],
    28.0: [3.00],
    29.0: [3.50],
    30.0: [3.50],
    31.0: [3.50],
    32.0: [3.50],
    33.0: [3.50],
    34.0: [4.00],
    35.0: [4.00],
    36.0: [4.00],
    37.0: [4.00],
    38.0: [4.00],
    39.0: [4.00],
    40.0: [4.50],
    41.0: [4.50],
    42.0: [4.50],
    43.0: [4.50],
    44.0: [4.50],
    45.0: [4.50],
    46.0: [5.00],
    47.0: [5.00],
    48.0: [5.00],
    49.0: [5.00],
    50.0: [5.00],
    51.0: [5.00],
    52.0: [5.00],
    53.0: [5.50],
    54.0: [5.50],
    55.0: [5.50],
    56.0: [5.50],
    57.0: [5.50],
    58.0: [5.50],
    59.0: [6.00],
    60.0: [6.00],
}

SMALL_V_PROFILE = ThreadTypeDefinition(
    name="3D-Printed V Small (2-12)",
    custom_name="3D-Printed V Small (2-12)",
    unit="mm",
    angle=60.0,
    sort_order=1,
    profile=Metric3DPrintedBySize(
        SMALL_METRIC_MAP,
        offsets=[0.10, 0.15, 0.20, 0.25, 0.30],
        flank_angle=60.0,
    ),
    output_filename="V_Small_2_12.xml",
)

LARGE_V_PROFILE = ThreadTypeDefinition(
    name="3D-Printed V Large (12-60)",
    custom_name="3D-Printed V Large (12-60)",
    unit="mm",
    angle=60.0,
    sort_order=2,
    profile=Metric3DPrintedBySize(
        LARGE_METRIC_MAP,
        offsets=[0.20, 0.25, 0.30, 0.40, 0.50],
        flank_angle=60.0,
    ),
    output_filename="V_Large_12_60.xml",
)


# ---------------------------------------------------------------------------
# 45 degree buttress profile
# ---------------------------------------------------------------------------


class BottleButtress(ThreadProfile):
    class Designation:
        def __init__(self, diameter: float, pitch: float, hand: str = "RH"):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.hand = hand
            self.name = f"B{designator(self.nominalDiameter)}x{designator(self.pitch)}-45deg {self.hand}"

    def __init__(
        self,
        size_pitch_map: Dict[float, Iterable[float]],
        offsets: Iterable[float],
        crest_fraction: float,
        root_fraction: float,
        height_fraction: float = 0.27,
        class_prefix: str = "C",
        hand: str = "RH",
    ):
        self.map = {
            float(size): sorted({float(pitch) for pitch in pitches})
            for size, pitches in size_pitch_map.items()
        }
        self.offsets = [float(offset) for offset in offsets]
        self.crest_fraction = float(crest_fraction)
        self.root_fraction = float(root_fraction)
        self.height_fraction = float(height_fraction)
        self.class_prefix = class_prefix
        self.hand = hand

    def sizes(self) -> Iterable[float]:
        return sorted(self.map.keys())

    def designations(self, size: float) -> Iterable[Designation]:
        return [BottleButtress.Designation(size, pitch, self.hand) for pitch in self.map[size]]

    def threads(self, designation: Designation) -> List[Thread]:
        base_major = designation.nominalDiameter
        pitch = designation.pitch
        ridge_height = pitch * self.height_fraction
        pitch_diameter = base_major - ridge_height
        minor_diameter = base_major - 2 * ridge_height

        threads: List[Thread] = []
        for offset in self.offsets:
            clazz = self._class_name(offset)

            external = Thread()
            external.gender = "external"
            external.clazz = clazz
            external.majorDia = base_major - offset
            external.pitchDia = pitch_diameter - offset
            external.minorDia = minor_diameter - offset
            threads.append(external)

            internal = Thread()
            internal.gender = "internal"
            internal.clazz = clazz
            internal.majorDia = base_major + offset
            internal.pitchDia = pitch_diameter + offset
            internal.minorDia = minor_diameter + offset
            internal.tapDrill = None
            threads.append(internal)

        return threads

    def _class_name(self, offset: float) -> str:
        hundredths = int(round(offset * 100))
        return f"{self.class_prefix}{hundredths:02d}"


BUTTRESS_MAP: Dict[float, Iterable[float]] = {
    # 12–24 mm → P = 3.0 mm
    12.0: [3.0],
    13.0: [3.0],
    14.0: [3.0],
    15.0: [3.0],
    16.0: [3.0],
    17.0: [3.0],
    18.0: [3.0],
    19.0: [3.0],
    20.0: [3.0],
    21.0: [3.0],
    22.0: [3.0],
    23.0: [3.0],
    24.0: [3.0],
    # 25–47 mm → P = 4.0 mm
    25.0: [4.0],
    26.0: [4.0],
    27.0: [4.0],
    28.0: [4.0],
    29.0: [4.0],
    30.0: [4.0],
    31.0: [4.0],
    32.0: [4.0],
    33.0: [4.0],
    34.0: [4.0],
    35.0: [4.0],
    36.0: [4.0],
    37.0: [4.0],
    38.0: [4.0],
    39.0: [4.0],
    40.0: [4.0],
    41.0: [4.0],
    42.0: [4.0],
    43.0: [4.0],
    44.0: [4.0],
    45.0: [4.0],
    46.0: [4.0],
    47.0: [4.0],
    # Mason jar specific (can have multiple pitches)
    48.0: [4.0, 4.233],
    49.0: [5.0],
    # 50–63 mm → P = 5.0 mm
    50.0: [5.0],
    51.0: [5.0],
    52.0: [5.0],
    53.0: [5.0],
    54.0: [5.0],
    55.0: [5.0],
    56.0: [5.0],
    57.0: [5.0],
    58.0: [5.0],
    59.0: [5.0],
    60.0: [5.0],
    61.0: [5.0],
    62.0: [5.0],
    63.0: [5.0],
}

BUTTRESS_PROFILE = ThreadTypeDefinition(
    name="3D-Printed Buttress 45deg (12-63)",
    custom_name="3D-Printed Buttress 45deg (12-63)",
    unit="mm",
    angle=45.0,
    sort_order=3,
    profile=BottleButtress(
        size_pitch_map=BUTTRESS_MAP,
        offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
        crest_fraction=0.42,
        root_fraction=0.24,
        height_fraction=0.27,
    ),
    output_filename="Buttress_12_63.xml",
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
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    for definition in definitions:
        output_path = output_dir / definition.output_filename
        tree = build_tree(definition)
        tree.write(str(output_path), encoding="UTF-8", xml_declaration=True)
        print(f"✓ Generated: {output_path.name}")


if __name__ == "__main__":
    print("=" * 70)
    print("Traditional 3D-Printable Thread Generator")
    print("=" * 70)
    print()
    print("Generating V-thread and Buttress profiles...")
    print()

    generate_all(
        [SMALL_V_PROFILE, LARGE_V_PROFILE, BUTTRESS_PROFILE],
        OUTPUT_DIR
    )

    print()
    print("Generated files:")
    print("  • V_Small_2_12.xml      - V-threads 2-12mm, 60° angle")
    print("  • V_Large_12_60.xml     - V-threads 12-60mm, 60° angle")
    print("  • Buttress_12_63.xml    - Buttress threads 12-63mm, 45° angle")
    print()
    print(f"Output location: {OUTPUT_DIR}")
    print()
