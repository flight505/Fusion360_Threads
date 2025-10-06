# Thread Generator Customization Guide

This directory contains Python scripts to generate custom Fusion 360 thread profile XML files.

## 📁 Generator Scripts

- **[traditional_threads.py](traditional_threads.py)** - V-threads and Buttress profiles
- **[ssr_threads.py](ssr_threads.py)** - Self-Supporting Rounded (SSR) profiles

## 🚀 Quick Start

### Generate Default Threads

```bash
# From the generators/ directory
python traditional_threads.py
python ssr_threads.py

# Or from project root
python generators/traditional_threads.py
python generators/ssr_threads.py
```

Generated XML files will appear in the `output/` directory.

### Using uv (Optional)

```bash
# From project root
uv sync
uv run python generators/ssr_threads.py
```

## 🔧 Customization Workflow

### 1. Copy the Script

Create your own customized version:

```bash
cd generators/
cp ssr_threads.py my_custom_threads.py
```

### 2. Edit the Configuration

Open `my_custom_threads.py` and modify the size/pitch mappings or parameters.

### 3. Generate Your XMLs

```bash
python my_custom_threads.py
```

### 4. Install in Fusion 360

Copy the generated XMLs from `output/` to your Fusion 360 ThreadData folder.

---

## 📝 Customization Examples

### Example 1: Add a Custom Bottle Size

**Goal:** Add 47mm diameter with 5.0mm pitch to SSR Large profile

**Edit `ssr_threads.py`:**

```python
# Find the LARGE_SSR_MAP dictionary (around line 210)
LARGE_SSR_MAP: Dict[float, Iterable[float]] = {
    42.0: [4.50],
    45.0: [4.50],
    47.0: [5.00],  # ← ADD THIS LINE
    48.0: [5.00],
    50.0: [5.00],
    52.0: [5.00],
    55.0: [5.50],
    58.0: [5.50],
    60.0: [5.50, 6.00],
}
```

**Run:** `python ssr_threads.py`

**Result:** `SSR_Large_42_60.xml` now includes SSR47x5.0 threads

### Example 2: Add Multiple Pitches for One Size

**Goal:** Add both 4.5mm and 5.0mm pitch options for 47mm

```python
LARGE_SSR_MAP: Dict[float, Iterable[float]] = {
    42.0: [4.50],
    45.0: [4.50],
    47.0: [4.50, 5.00],  # ← Multiple pitches
    48.0: [5.00],
    # ...
}
```

### Example 3: Change Tolerance Classes

**Goal:** Add tighter tolerances (T05, T08) for precision parts

**Edit the profile definition (around line 228):**

```python
SMALL_SSR_PROFILE = ThreadTypeDefinition(
    # ...
    profile=SelfSupportingRounded(
        SMALL_SSR_MAP,
        offsets=[0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35],  # ← Added T05, T08
        # ...
    ),
    # ...
)
```

### Example 4: Adjust Thread Depth

**Goal:** Make threads deeper for stronger engagement

**Edit the profile parameters:**

```python
LARGE_SSR_PROFILE = ThreadTypeDefinition(
    # ...
    profile=SelfSupportingRounded(
        LARGE_SSR_MAP,
        offsets=[0.20, 0.25, 0.30, 0.35, 0.40, 0.50],
        flank_angle=30.0,
        thread_depth_ratio=0.40,  # ← Changed from 0.35 to 0.40 (deeper)
        crest_round_ratio=0.15,
        root_round_ratio=0.20,
    ),
    # ...
)
```

⚠️ **Warning:** Deeper threads create steeper overhangs. Stay under 0.45 to maintain <45° overhangs.

### Example 5: Change Flank Angle

**Goal:** Make threads even more printable with shallower angle

```python
LARGE_SSR_PROFILE = ThreadTypeDefinition(
    # ...
    profile=SelfSupportingRounded(
        LARGE_SSR_MAP,
        offsets=[0.20, 0.25, 0.30, 0.35, 0.40, 0.50],
        flank_angle=25.0,  # ← Changed from 30.0 to 25.0 (shallower)
        thread_depth_ratio=0.35,
        # ...
    ),
    # ...
)
```

### Example 6: Create a New Size Range

**Goal:** Create extra-large threads (60-100mm)

```python
# 1. Define the size map
XL_SSR_MAP: Dict[float, Iterable[float]] = {
    60.0: [6.00],
    65.0: [6.50],
    70.0: [7.00],
    75.0: [7.50],
    80.0: [8.00],
    85.0: [8.50],
    90.0: [9.00],
    95.0: [9.50],
    100.0: [10.00],
}

# 2. Create the profile definition
XL_SSR_PROFILE = ThreadTypeDefinition(
    name="3D-Print Self-Supporting XL (60-100)",
    custom_name="3D-Print Self-Supporting XL (60-100)",
    unit="mm",
    angle=30.0,
    sort_order=13,  # After existing profiles
    profile=SelfSupportingRounded(
        XL_SSR_MAP,
        offsets=[0.25, 0.30, 0.40, 0.50, 0.60],  # Looser tolerances for large sizes
        flank_angle=30.0,
        thread_depth_ratio=0.35,
        crest_round_ratio=0.15,
        root_round_ratio=0.20,
    ),
    output_filename="SSR_XL_60_100.xml",
)

# 3. Add to generation list (at bottom of file)
if __name__ == "__main__":
    # ...
    generate_all([
        SMALL_SSR_PROFILE,
        MEDIUM_SSR_PROFILE,
        LARGE_SSR_PROFILE,
        XL_SSR_PROFILE,  # ← Add your new profile
    ], OUTPUT_DIR)
```

---

## 📊 Parameter Reference

### Size/Pitch Mapping

```python
SIZE_MAP: Dict[float, Iterable[float]] = {
    diameter1: [pitch1, pitch2],  # Multiple pitches
    diameter2: [pitch],           # Single pitch
}
```

- **Key (diameter):** Nominal thread diameter in mm
- **Value (pitches):** List of available pitches for that diameter

### Tolerance Offsets

```python
offsets=[0.10, 0.15, 0.20, 0.25, 0.30]
```

- **Units:** Radial clearance in mm
- **Class name:** Offset × 100 (e.g., 0.25 → T25 or C25)
- **Tight fit:** 0.05-0.15mm
- **Standard fit:** 0.20-0.30mm
- **Loose fit:** 0.35-0.50mm

### Thread Geometry Parameters (SSR only)

| Parameter | Default | Range | Effect |
|-----------|---------|-------|--------|
| `flank_angle` | 30.0° | 25-35° | Angle from vertical. Lower = easier to print |
| `thread_depth_ratio` | 0.35 | 0.30-0.45 | Depth as fraction of pitch. Higher = stronger |
| `crest_round_ratio` | 0.15 | 0.10-0.25 | Crest rounding. Higher = more rounded |
| `root_round_ratio` | 0.20 | 0.15-0.30 | Root rounding. Higher = more rounded |

⚠️ **Keep actual overhang under 45°:**
- Calculate: `overhang ≈ flank_angle + (thread_depth_ratio × flank_angle)`
- With defaults: `30° + (0.35 × 30°) ≈ 35°` ✓

### Profile Definition

```python
PROFILE = ThreadTypeDefinition(
    name="Display Name",              # Shown in Fusion 360 dropdown
    custom_name="Display Name",       # Usually same as name
    unit="mm",                        # Always "mm" for metric
    angle=30.0,                       # Thread angle (for display)
    sort_order=10,                    # Order in Fusion dropdown
    profile=SelfSupportingRounded(    # Profile class
        SIZE_MAP,
        offsets=[...],
        # ... parameters
    ),
    output_filename="Output.xml",    # Generated file name
)
```

---

## 🧪 Testing Your Custom Threads

### 1. Generate Test Piece

Create a simple threaded cylinder in Fusion 360:
- 20mm diameter, 30mm tall
- Apply your custom thread
- Export as STL

### 2. Print Test Matrix

Print with 3 different tolerance classes:
- Tight (e.g., T15)
- Medium (e.g., T25)
- Loose (e.g., T35)

### 3. Evaluate Fit

Test thread engagement:
- Should thread smoothly without forcing
- 1-2 full rotations to engage
- No binding or excessive play

### 4. Iterate

Adjust tolerances or geometry based on results.

---

## 🔍 Advanced Customization

### Custom Thread Profile Class

Want to create entirely new thread geometry? You can subclass `ThreadProfile`:

```python
class MyCustomThread(ThreadProfile):
    class Designation:
        def __init__(self, diameter: float, pitch: float):
            self.nominalDiameter = float(diameter)
            self.pitch = float(pitch)
            self.name = f"Custom{diameter}x{pitch}"

    def __init__(self, size_pitch_map, offsets):
        self.map = {float(s): sorted(pitches) for s, pitches in size_pitch_map.items()}
        self.offsets = [float(o) for o in offsets]

    def sizes(self):
        return sorted(self.map.keys())

    def designations(self, size):
        return [MyCustomThread.Designation(size, p) for p in self.map[size]]

    def threads(self, designation):
        # Calculate your custom thread geometry here
        # Return list of Thread objects with majorDia, pitchDia, minorDia
        pass
```

See existing classes in the generator scripts for examples.

---

## 💡 Tips

1. **Start small:** Modify one parameter at a time
2. **Keep backups:** Copy scripts before major changes
3. **Test thoroughly:** Print test pieces before production
4. **Document changes:** Add comments explaining your modifications
5. **Share results:** If you create useful profiles, consider contributing them

---

## 🐛 Troubleshooting

### Script Errors

**"ModuleNotFoundError"**
- No external dependencies needed - uses Python standard library only
- Ensure Python 3.9+ is installed

**"FileNotFoundError" for output**
- Output directory is created automatically
- Check file permissions

### Fusion 360 Not Showing Threads

**Thread type doesn't appear:**
- Verify XML file is in correct ThreadData folder
- Restart Fusion 360 completely
- Check XML syntax (run script again to regenerate)

**Thread sizes missing:**
- Check size/pitch map includes your desired sizes
- Verify XML was regenerated after changes

### Print Quality Issues

**Threads drooping:**
- Reduce `flank_angle` (25° instead of 30°)
- Decrease `thread_depth_ratio` (0.30 instead of 0.35)
- Improve cooling in slicer

**Threads too tight:**
- Increase tolerance offsets
- Add looser classes (0.35, 0.40, 0.50)

**Threads too loose:**
- Decrease tolerance offsets
- Add tighter classes (0.05, 0.08, 0.10)

---

## 📚 Further Reading

- [SSR Thread Documentation](../docs/SSR_THREADS.md) - Design principles
- [Installation Guide](../docs/INSTALLATION.md) - Print settings
- [Fusion 360 Thread XML Format](https://knowledge.autodesk.com/support/fusion-360/learn-explore/caas/sfdcarticles/sfdcarticles/Custom-Threads-in-Fusion-360.html) - Official docs

---

## 🤝 Contributing

Created useful custom thread profiles? Share them!

1. Fork the repository
2. Add your generator script to `generators/`
3. Generate example XMLs for `examples/`
4. Update documentation
5. Submit a pull request

---

**Happy customizing!** 🎉
