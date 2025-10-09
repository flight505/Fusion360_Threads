# Triple-Start Thread Generator Add-In for Fusion 360

Automates the creation of segmented triple-start threads optimized for 3D printing. This add-in eliminates the tedious manual process of creating functional triple-start threads with proper alignment, chamfers, and engagement features.

## Features

- **Face-Based Selection**: Simply select cylindrical faces for male (external) and female (internal) threads
- **Multiple Thread Profiles**: V-thread (60°), Buttress (45°), and Rounded profiles
- **Automatic Parameter Suggestion**: Suggests optimal pitch and tolerances based on diameter
- **Segmented Geometry**: Creates 60° thread segments at 0°, 120°, 240° with gaps between
- **Lead-In Chamfers**: Automatic beveled edges for easy thread engagement
- **Alignment Stops**: Geometric features that create tactile "click" when fully engaged
- **3D Print Optimized**: Built-in tolerances and geometry optimized for FDM printing

## Installation

### Method 1: Using Fusion 360 Scripts and Add-ins Dialog

1. Download the `TripleStartThreads` folder
2. Open Fusion 360
3. Go to **UTILITIES** > **ADD-INS** > **Scripts and Add-Ins**
4. Click the **Add-Ins** tab
5. Click the **+** (green plus) button next to "My Add-Ins"
6. Navigate to and select the `TripleStartThreads` folder
7. Click **Run** to load the add-in

### Method 2: Manual Installation

1. Locate your Fusion 360 add-ins folder:
   - **Windows**: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`
   - **macOS**: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/`

2. Copy the entire `TripleStartThreads` folder to this location

3. Restart Fusion 360

4. Go to **UTILITIES** > **ADD-INS** > **Scripts and Add-Ins**

5. Find "Triple-Start Thread Generator" in the list and click **Run**

## Quick Start

### Creating Your First Thread Pair

1. Create two components in Fusion 360:
   - Male component: Cylinder (e.g., 19.5mm diameter, 30mm tall)
   - Female component: Cylinder with hole (e.g., 20.5mm outer, 20.0mm hole, 30mm tall)

2. Launch the add-in:
   - Go to **CREATE** tab > **Thread** panel
   - Click **"Create Triple-Start Thread"**

3. Select faces:
   - Click on the cylindrical surface of the male shaft
   - Click on the cylindrical hole surface of the female part

4. Adjust parameters (or use suggested defaults):
   - **Profile**: V-Thread (60°)
   - **Pitch**: 2.5mm (Lead will be 7.5mm for triple-start)
   - **Tolerance**: C25 (0.25mm radial clearance)
   - **Segment Arc**: 60° (standard)

5. Enable features:
   - ✓ Add Lead-In Chamfers (1.0mm)
   - ✓ Add Alignment Stops (Ramp type)

6. Click **OK** to generate threads

7. Export both parts as STL and 3D print

8. Test engagement - should thread smoothly with satisfying click!

## Parameters Explained

### Thread Profile

- **V-Thread (60°)**: Standard metric thread profile, symmetric, general purpose
- **Buttress (45°)**: Asymmetric profile, optimized for jar lids and one-way loading
- **Rounded V**: V-thread with rounded crest/root for improved printability

### Pitch

- **Geometric Pitch**: Distance between adjacent threads (NOT lead)
- **Lead**: Axial advance per revolution = Pitch × 3 (for triple-start)
- **Suggested Values**: Auto-calculated based on diameter
  - 12-15mm → 1.5mm pitch (4.5mm lead)
  - 15-25mm → 2.0-2.5mm pitch (6.0-7.5mm lead)
  - 25-40mm → 3.0-4.0mm pitch (9.0-12.0mm lead)
  - 40-60mm → 4.5-6.0mm pitch (13.5-18.0mm lead)

### Tolerance Classes

- **C15 (0.15mm)**: Tight fit, requires very accurate printer calibration
- **C20 (0.20mm)**: Snug fit, good for smaller threads (< 20mm)
- **C25 (0.25mm)**: Standard fit, recommended starting point (default)
- **C30 (0.30mm)**: Looser fit, good for larger threads (> 40mm)
- **C40 (0.40mm)**: Loose fit, for quick assembly or less accurate printers
- **Custom**: Specify your own radial clearance

### Segment Arc

- **60°**: Standard segment length (recommended)
- **45°**: Shorter segments, may be easier to print vertically
- **90°**: Longer segments, stronger engagement but more overhang

### Lead-In Chamfers

- Beveled edges at thread starts
- Makes initial engagement easier
- Recommended: 1.0mm at 45° angle
- External chamfer typically 0.5-1.0mm
- Internal chamfer typically 1.0-2.0mm

### Alignment Stops

- **Ramp**: Gradual slope at segment ends (recommended)
- **Flat**: Hard stop perpendicular to thread
- **Detent**: Small indent for tactile feedback

These create the satisfying "click" when threads are fully engaged and prevent over-rotation.

## Design Guidelines

### Diameter Recommendations

- **Minimum**: 12mm (smaller may be unreliable)
- **Optimal**: 20-40mm (best balance of strength and printability)
- **Maximum**: 60mm (larger may need increased tolerances)

### Wall Thickness

- **External threads**: Shaft diameter should support thread depth
- **Internal threads**: Wall thickness ≥ 1.5 × thread depth
- **Thread depth**: Approximately 0.625 × pitch

### Print Length

- **Minimum**: 1.5 full turns (1.5 × lead)
- **Recommended**: 2-3 full turns for good engagement
- **Example**: For 2.5mm pitch (7.5mm lead), use ≥ 22mm length

### Print Orientation

**Vertical (Recommended):**
- Print threads facing up
- Segmented design minimizes overhang issues
- Better for functional strength

**Horizontal:**
- May require support material
- Stronger layer adhesion perpendicular to thread
- Good for display/non-functional parts

## 3D Printing Tips

### Slicer Settings

- **Layer Height**: 0.12-0.15mm for smooth threads
- **Perimeters**: 3-4 walls minimum
- **Infill**: 20-30% (threads are mostly perimeter)
- **Speed**: 40-50mm/s for thread features
- **Cooling**: Maximum fan for overhangs

### Material Recommendations

- **PETG**: Best choice - strong, slight flex, low friction
- **PLA**: Works well, but brittle under stress
- **ABS**: Higher temperature resistance, more warping
- **TPU**: Functional threads possible with tight tolerances

### Post-Processing

- **Remove strings**: Carefully clean any stringing between segments
- **Test fit**: Try engagement before full assembly
- **Sanding**: Light sanding with 400+ grit if binding occurs
- **Lubrication**: Dry lubricant (PTFE spray) for smooth operation

## Troubleshooting

### Threads Too Tight

- Increase tolerance class (C25 → C30 → C40)
- Check printer calibration (flow rate, extrusion multiplier)
- Lightly sand male thread crests

### Threads Too Loose

- Decrease tolerance class (C25 → C20 → C15)
- Verify no under-extrusion
- Check filament diameter setting in slicer

### Threads Not Engaging

- Check segment alignment (should be at 0°, 120°, 240°)
- Verify chamfers are present
- Ensure threads printed without failures
- Check for warping or dimensional inaccuracy

### No "Click" Feel

- Verify alignment stops are enabled
- Increase stop prominence
- Check that stop type matches design intent
- May need physical testing iteration

### Print Failures

- Reduce segment arc angle (60° → 45°)
- Increase layer height slightly for robustness
- Add brim for better bed adhesion
- Improve cooling for overhangs

## Known Limitations

### Current Version (1.0.0)

- **Thread generation not yet implemented**: Current version provides UI and validation only
- **Manual workflow required**: Use generated parameters to create threads manually
- **No preview**: Cannot preview threads before generation (planned for v1.1)
- **Single profile at a time**: Cannot mix profiles in one operation

### Fusion 360 API Limitations

- Complex helical sweeps may be slow on older hardware
- Very large threads (> 100mm) may cause performance issues
- Some advanced profiles may require manual sketch editing

## Development Roadmap

### Version 1.1 (Next Release)

- [ ] Complete thread geometry generation
- [ ] Add preview mode with transparency
- [ ] Implement all alignment stop types
- [ ] Add export presets for common slicers

### Version 1.2

- [ ] Support for 2-start, 4-start, 5-start threads
- [ ] Custom thread profile editor
- [ ] Thread strength calculator
- [ ] Preset library management

### Version 2.0

- [ ] Assembly-level thread pairing
- [ ] Automatic tolerance testing
- [ ] G-code post-processor integration
- [ ] Physical test piece generator

## Contributing

This add-in is part of the Fusion360_Threads project. Contributions welcome!

- **Report Issues**: GitHub Issues
- **Submit Improvements**: Pull Requests
- **Share Results**: Post your successful prints!

## License

MIT License - Free for personal and commercial use

## Credits

- Based on research from the Fusion360_Threads XML generator project
- Thread geometry calculations from ISO metric thread standards
- 3D printing optimizations from community testing

## Support

- **Documentation**: See `/docs/TRIPLE_START_ADDIN_GUIDE.md` (coming soon)
- **Examples**: Check `/examples/fusion360_scripts/` folder
- **Issues**: Report on GitHub

---

**Version**: 1.0.0  
**Last Updated**: January 2025  
**Status**: Alpha (UI Complete, Geometry Generation In Progress)

