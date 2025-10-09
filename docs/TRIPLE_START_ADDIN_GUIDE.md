# Triple-Start Thread Add-In User Guide

Complete guide to using the Triple-Start Thread Generator add-in for Fusion 360.

## Table of Contents

1. [Overview](#overview)
2. [Installation](#installation)
3. [Quick Start Tutorial](#quick-start-tutorial)
4. [Detailed Parameter Reference](#detailed-parameter-reference)
5. [Design Best Practices](#design-best-practices)
6. [3D Printing Guide](#3d-printing-guide)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Techniques](#advanced-techniques)
9. [FAQ](#faq)

---

## Overview

### What is a Segmented Triple-Start Thread?

A segmented triple-start thread is a specialized thread design optimized for 3D printing:

**Triple-Start:**
- Three separate thread helixes starting at 0°, 120°, and 240°
- Lead = 3 × Pitch (3× faster travel per revolution than single-start)
- Perfect for quick-action closures (1-2 turn open/close)

**Segmented:**
- Each thread helix is broken into segments (typically 60° arc length)
- Gaps between segments (typically 60°)
- Enables vertical 3D printing without excessive overhangs
- Provides defined engagement points for tactile "click"

**Why This Design?**

Traditional continuous triple-start threads are difficult to 3D print vertically due to continuous helical overhangs. Segmented design:
- ✓ Reduces overhang difficulty
- ✓ Creates clear start/stop positions
- ✓ Enables proper thread alignment
- ✓ Provides satisfying tactile engagement feedback
- ✓ Works reliably with FDM printing

---

## Installation

### Prerequisites

- Fusion 360 (2022 or later recommended)
- Python environment (included with Fusion 360)
- Basic familiarity with Fusion 360 modeling

### Step-by-Step Installation

#### Method 1: Recommended (Add-Ins Dialog)

1. **Download the Add-In**
   - Clone or download the Fusion360_Threads repository
   - Navigate to `fusion360_addins/TripleStartThreads/`

2. **Open Fusion 360**
   - Launch Fusion 360

3. **Access Add-Ins Manager**
   - Click **UTILITIES** tab in toolbar
   - Click **ADD-INS** button
   - Select **Scripts and Add-Ins** from dropdown

4. **Add the Add-In**
   - Click the **Add-Ins** tab (not Scripts)
   - Click the **+** (green plus) button next to "My Add-Ins"
   - Browse to the `TripleStartThreads` folder
   - Select the folder (not individual files)
   - Click **Select Folder** / **Open**

5. **Run the Add-In**
   - Find "Triple-Start Thread Generator" in the list
   - Click **Run**
   - You should see a confirmation message

6. **Set to Run on Startup (Optional)**
   - Check the "Run on Startup" checkbox
   - Add-in will load automatically when Fusion 360 starts

#### Method 2: Manual Installation

1. **Locate Add-Ins Folder**
   
   **Windows:**
   ```
   %APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\
   ```
   
   **macOS:**
   ```
   ~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/
   ```

2. **Copy Files**
   - Copy the entire `TripleStartThreads` folder to the AddIns directory
   - Verify the structure:
     ```
     AddIns/
       └── TripleStartThreads/
           ├── TripleStartThreads.py
           ├── TripleStartThreads.manifest
           ├── README.md
           ├── commands/
           ├── lib/
           └── resources/
     ```

3. **Restart Fusion 360**

4. **Load the Add-In**
   - Follow steps 3-5 from Method 1

### Verification

After installation, verify the add-in is loaded:

1. Switch to **CREATE** workspace
2. Look in the **SOLID** tab
3. Find the **Thread** panel (or **CREATE** panel)
4. You should see "Create Triple-Start Thread" button

---

## Quick Start Tutorial

### Project 1: Simple Bottle Cap (M20 Thread)

Let's create a basic threaded bottle with cap using triple-start threads.

#### Part 1: Create the Bottle

1. **New Design**
   - File → New Design

2. **Create Bottle Body**
   - CREATE → Cylinder
   - Diameter: 50mm
   - Height: 100mm
   - Click OK

3. **Create Neck**
   - CREATE → Cylinder (on top face)
   - Diameter: 24mm
   - Height: 20mm
   - Click OK

4. **Create Thread Face (Internal)**
   - CREATE → Hole
   - Select top face of neck
   - Diameter: 20.5mm
   - Depth: 15mm
   - Click OK

#### Part 2: Create the Cap

1. **New Component**
   - Right-click in browser → New Component
   - Name it "Cap"

2. **Create Cap Body**
   - CREATE → Cylinder
   - Diameter: 28mm
   - Height: 20mm

3. **Create Inner Boss**
   - CREATE → Cylinder (on bottom face)
   - Diameter: 19.5mm
   - Height: 15mm
   - Operation: Join
   - Click OK

#### Part 3: Generate Triple-Start Threads

1. **Launch Add-In**
   - CREATE tab → Thread panel
   - Click "Create Triple-Start Thread"

2. **Select Faces**
   - **Male Face**: Click on the outer cylindrical surface of the cap's inner boss (19.5mm dia)
   - **Female Face**: Click on the inner cylindrical surface of the bottle neck hole (20.5mm dia)

3. **Review Suggested Parameters**
   - The add-in should suggest:
     - Pitch: 2.5mm (Lead: 7.5mm)
     - Tolerance: C25 (0.25mm)
   - These are good defaults, use them

4. **Configure Options**
   - Profile: V-Thread (60°) ✓
   - Segment Arc: 60° ✓
   - Add Lead-In Chamfers: ✓ (1.0mm)
   - Add Alignment Stops: ✓ (Ramp type)

5. **Generate**
   - Click OK
   - Threads will be generated on both parts

6. **Save**
   - File → Save
   - Name: "Bottle_With_Triple_Start_Threads"

#### Part 4: 3D Print and Test

1. **Export Parts**
   - Right-click bottle component → Save As STL
   - Right-click cap component → Save As STL

2. **Slice with Recommended Settings**
   - Layer Height: 0.15mm
   - Perimeters: 4
   - Infill: 20%
   - Speed: 40mm/s
   - Material: PETG

3. **Print**
   - Print bottle neck facing up
   - Print cap with inner boss facing up
   - No supports needed (segmented design!)

4. **Test Engagement**
   - Clean any stringing
   - Threads should engage smoothly
   - ~1.5 turns to fully engage
   - Should feel "click" or resistance at full engagement

**Troubleshooting:**
- Too tight? Sand male thread crests lightly
- Too loose? Print with C20 tolerance instead
- No click? Verify alignment stops were created

---

## Detailed Parameter Reference

### Face Selection

#### Male Face (External Thread)

**What to Select:**
- Outer cylindrical surface of shaft/boss
- Must be cylindrical (not tapered or irregular)
- Diameter should be slightly smaller than female

**Tips:**
- For caps: Select the inner boss outer surface
- For screws: Select the shaft outer surface
- Verify face is highlighted before clicking

**Common Mistakes:**
- Selecting flat face instead of cylindrical surface
- Selecting female (hole) face here
- Selecting tapered surfaces

#### Female Face (Internal Thread)

**What to Select:**
- Inner cylindrical surface of hole
- Must be cylindrical (straight wall hole)
- Diameter should be slightly larger than male

**Tips:**
- For bottles: Select the neck hole inner surface
- For nuts: Select the through-hole inner surface
- May need to rotate view to see inside

**Common Mistakes:**
- Selecting outer surface instead of inner
- Selecting hole bottom face
- Selecting counterbore shoulder

### Thread Profile Types

#### V-Thread (60°)

**Description:**
- Standard metric thread profile
- Symmetric 60° flanks
- Universal, general-purpose

**When to Use:**
- General threading applications
- Standard bottle/jar threads
- When compatibility matters

**Characteristics:**
- Strength: Good
- Printability: Good
- Engagement: Smooth
- Suitable diameters: 12-60mm

#### Buttress (45°)

**Description:**
- Asymmetric profile
- 7° load-bearing flank
- 45° following flank

**When to Use:**
- Jar/container lids
- One-way loading (screw on, stays on)
- Applications requiring torque resistance

**Characteristics:**
- Strength: Excellent (one direction)
- Printability: Very Good
- Engagement: Requires specific orientation
- Suitable diameters: 20-60mm

#### Rounded V

**Description:**
- V-thread with rounded crest/root
- Smoother profile transitions
- FDM-optimized

**When to Use:**
- Maximum printability required
- Reduced stress concentrations
- Display/decorative applications

**Characteristics:**
- Strength: Good
- Printability: Excellent
- Engagement: Very smooth
- Suitable diameters: 15-60mm

### Pitch Selection

**Formula:** Lead = Pitch × 3 (for triple-start)

**Recommended Values:**

| Diameter Range | Pitch | Lead | Turns for 20mm |
|---------------|-------|------|----------------|
| 12-15mm | 1.5mm | 4.5mm | 4.4 |
| 15-19mm | 2.0mm | 6.0mm | 3.3 |
| 19-25mm | 2.5mm | 7.5mm | 2.7 |
| 25-34mm | 3.0-3.5mm | 9.0-10.5mm | 2.0-2.2 |
| 34-46mm | 4.0-4.5mm | 12.0-13.5mm | 1.5-1.7 |
| 46-60mm | 5.0-6.0mm | 15.0-18.0mm | 1.1-1.3 |

**Considerations:**
- **Smaller Pitch**: More turns required, stronger engagement, harder to print
- **Larger Pitch**: Fewer turns, faster operation, easier to print
- **Helix Angle**: Should be < 10° from horizontal for good printability

**Auto-Suggestion:**
The add-in automatically suggests optimal pitch based on selected face diameters. Trust the suggestion unless you have specific requirements.

### Tolerance Classes

**Understanding Radial Clearance:**
- Tolerance = radial gap between male and female threads
- Total diametral clearance = 2 × tolerance
- Accounts for print inaccuracies, material shrinkage, layer imperfections

**Class Definitions:**

| Class | Offset | Application | Print Difficulty |
|-------|--------|-------------|------------------|
| C15 | 0.15mm | Precision, small threads | High (requires calibration) |
| C20 | 0.20mm | Snug fit, quality printers | Medium |
| C25 | 0.25mm | Standard, most applications | Low (recommended) |
| C30 | 0.30mm | Loose, large threads | Very Low |
| C40 | 0.40mm | Very loose, quick assembly | Very Low |
| Custom | User-defined | Special requirements | Varies |

**Selection Guide:**

**Choose C15 if:**
- Printer is well-calibrated
- Need tight, precision fit
- Diameter < 15mm
- Using quality material (PETG, ABS)

**Choose C20 if:**
- Good printer calibration
- Diameter 15-25mm
- Want snug fit without force

**Choose C25 if:** (DEFAULT)
- Starting point / testing
- Diameter 20-40mm
- Average printer calibration
- General purpose

**Choose C30 if:**
- Diameter > 40mm
- Printer calibration uncertain
- Want easy assembly
- Using flexible materials

**Choose C40 if:**
- Diameter > 50mm
- Prioritize ease of assembly over precision
- Dealing with material shrinkage issues

**Custom Tolerance:**
Use when:
- Iterating based on test prints
- Specific printer characteristics known
- Unusual material properties
- Extreme size ranges

### Segment Arc Angle

**Definition:** Angular length of each thread segment (in degrees)

**Options:**
- **30°**: Very short segments, very easy to print, weaker engagement
- **45°**: Short segments, easy to print, good balance
- **60°** (DEFAULT): Standard, good balance of strength and printability
- **75°**: Longer segments, stronger, slightly harder to print
- **90°**: Long segments, strongest, most overhang challenge

**Considerations:**
- Segment arc + gap arc ≈ 120° (for equal gaps)
- Smaller arcs = more start/stop points = more alignment potential
- Larger arcs = smoother engagement = better strength

**Recommendation:** Start with 60°, only adjust if print quality issues occur

### Lead-In Chamfers

**Purpose:**
- Guide threads into alignment during initial engagement
- Prevent cross-threading
- Reduce engagement force

**Parameters:**
- **Distance**: Typically 0.5-2.0mm
- **Angle**: Typically 45° (fixed)

**External Thread Chamfer:**
- Applied to segment starts (top/bottom edges)
- Smaller chamfer (0.5-1.0mm) typical
- Bevels the sharp thread crest

**Internal Thread Chamfer:**
- Applied to hole entrance
- Larger chamfer (1.0-2.0mm) typical
- Creates funnel effect for engagement

**When to Use:**
- Almost always recommended (default: ON)
- Especially critical for tight tolerances
- May omit for display/non-functional threads

**When to Increase Distance:**
- Tight tolerances (C15, C20)
- User will be blind-assembling
- Maximum ease of use required

**When to Decrease Distance:**
- Maximum thread depth needed
- Aesthetics (chamfer visible)
- Very short thread length

### Alignment Stops

**Purpose:**
- Define maximum engagement depth
- Create tactile/audible "click" feedback
- Prevent over-rotation
- Ensure consistent alignment

**Stop Types:**

#### Ramp (Recommended)

**Description:**
- Gradual slope at segment end
- Typically 15-30° ramp angle
- 1-2mm ramp length

**Advantages:**
- Easy to print
- Gradual resistance increase
- Clear tactile feedback

**Best For:**
- General purpose
- Bottle caps
- Quick-action closures

#### Flat

**Description:**
- Hard perpendicular stop
- Vertical wall at segment end
- Immediate resistance

**Advantages:**
- Strongest stop
- Most precise alignment
- Distinct hard stop

**Best For:**
- Precision assemblies
- When exact position critical
- Bayonet-mount style connections

#### Detent

**Description:**
- Small indent/dimple
- Typically 0.5mm depth
- Creates "snap" feeling

**Advantages:**
- Subtle tactile click
- Reversible (can back out)
- Smooth in both directions

**Best For:**
- Adjustable assemblies
- Multiple engagement positions
- Reduced friction desired

**When to Disable:**
- Continuous rotation needed (no hard stop)
- Thread is self-aligning via other features
- Purely decorative threads

---

## Design Best Practices

### Choosing Dimensions

#### Diameter Guidelines

**Small (12-20mm):**
- Use C15-C20 tolerance
- Pitch: 1.5-2.0mm
- Layer height: ≤0.12mm for quality
- Applications: Small caps, vials, pens

**Medium (20-40mm):**
- Use C20-C25 tolerance
- Pitch: 2.5-4.0mm
- Layer height: 0.12-0.15mm
- Applications: Bottles, jars, containers

**Large (40-60mm):**
- Use C25-C30 tolerance
- Pitch: 4.5-6.0mm
- Layer height: 0.15-0.20mm
- Applications: Large containers, industrial

**Extra Large (> 60mm):**
- Use C30-C40 tolerance
- Consider single-start threads instead
- May need manual support strategies

#### Thread Length

**Minimum Viable:**
- 1.5 full turns (1.5 × lead)
- Example: 2.5mm pitch → 7.5mm lead → 11.3mm minimum length

**Recommended:**
- 2-3 full turns
- Example: 2.5mm pitch → 7.5mm lead → 15-22mm length

**Maximum Useful:**
- 4-5 turns (diminishing returns after)
- Longer = more print time without added benefit

**Special Cases:**
- Bayonet mount: 0.25-0.5 turns sufficient
- Fine adjustment: 5+ turns for precision

#### Wall Thickness

**External Threads:**
- Shaft diameter ≥ minor diameter + 2mm
- Example: 20mm nominal, 1.5mm thread depth → 18mm minor → need ≥ 20mm shaft

**Internal Threads:**
- Wall thickness ≥ 1.5 × thread depth
- Example: 20mm hole, 1.5mm depth → need ≥ 2.25mm wall
- Outer diameter ≥ hole diameter + (2 × 1.5 × depth)
- For 20mm hole with 1.5mm depth → 20mm + (2 × 1.5 × 1.5) = 24.5mm outer diameter minimum

### Material Considerations

#### PETG (Recommended)

**Advantages:**
- Slight flex prevents breaking
- Low friction
- Excellent layer adhesion
- Minimal warping

**Settings:**
- Temperature: 235-250°C
- Bed: 80-90°C
- Speed: 40-50mm/s for threads

#### PLA

**Advantages:**
- Easiest to print
- Good dimensional accuracy
- Inexpensive

**Disadvantages:**
- Brittle under stress
- Can strip threads
- Higher friction

**Settings:**
- Temperature: 200-220°C
- Bed: 50-60°C
- Speed: 50-60mm/s

#### ABS

**Advantages:**
- Higher temperature resistance
- Strong and durable
- Good for outdoor use

**Disadvantages:**
- Warping challenges
- Requires enclosure
- Fumes

**Settings:**
- Temperature: 240-260°C
- Bed: 100-110°C
- Enclosure required
- Speed: 40-50mm/s

#### TPU/Flexible

**Special Considerations:**
- Use tighter tolerances (C15-C20)
- Material compresses during engagement
- Slower print speeds (20-30mm/s)
- May need design iteration

### Assembly Design

#### Clearances

Beyond thread tolerance, consider:
- **Shoulder clearance**: 0.5-1.0mm gap where parts mate
- **Alignment features**: Chamfers, tapers, guides
- **Retention**: O-rings, snap features, set screws

#### Sealing

For liquid-tight assemblies:
- Add O-ring groove
- Compression fit with gasket
- Tapered seat for seal
- Thread sealant compatible with material

#### Strength

Avoid:
- Thin walls near threads
- Sharp internal corners (stress concentrations)
- Threads at component boundaries

Add:
- Fillets at base of threads
- Ribbing for large thin-walled parts
- Chamfers to reduce stress

---

## 3D Printing Guide

### Pre-Print Checklist

- [ ] Threads oriented correctly (usually vertical)
- [ ] No supports touching thread surfaces
- [ ] Slicer shows complete thread geometry
- [ ] Layer height appropriate for size
- [ ] Print temperature calibrated
- [ ] Bed adhesion strategy selected

### Slicer Configuration

#### Recommended Settings (PrusaSlicer/Orca Slicer)

```
Layer Height: 0.12-0.15mm
First Layer: 0.20mm
Perimeters: 4
Infill: 20-30%
Infill Pattern: Gyroid or Grid

External Perimeter Speed: 40mm/s
Internal Perimeter Speed: 50mm/s
Infill Speed: 60mm/s

Cooling: 100% (PETG: 50-60%)
Minimum Layer Time: 10 seconds

Retraction Distance: 0.8mm (direct drive) / 6mm (Bowden)
Retraction Speed: 40mm/s

Supports: None for threads
Brim: 5-8mm recommended
```

#### Cura Settings

```
Layer Height: 0.12-0.15mm
Wall Line Count: 4
Infill Density: 20-30%

Print Speed: 50mm/s
Wall Speed: 40mm/s

Enable Retraction: Yes
Retraction Distance: 5-6mm
Retraction Speed: 40mm/s

Enable Cooling: Yes
Fan Speed: 100% (PETG: 40-50%)

Build Plate Adhesion: Brim
```

### Orientation Strategies

#### Male (External) Threads

**Option 1: Vertical (Recommended)**
```
     ╱╲╱╲╱╲  ← Threads on top
    ╱      ╲
   ╱        ╲
  ╱          ╲
 └─  ────────┘ ← Base on bed
```

**Advantages:**
- Threads perpendicular to layers = stronger
- Segmented design minimizes overhangs
- Natural print orientation

**Disadvantages:**
- Slight overhang on thread flanks
- May need elephant foot compensation

**Option 2: Horizontal**
```
  ──┬────────┬──
    │████████│  ← Threads on side
    │████████│
  ──┴────────┴──
  ▔▔▔▔▔▔▔▔▔▔▔▔ ← Bed
```

**Advantages:**
- Perfect layer adhesion direction
- Stronger for axial loads

**Disadvantages:**
- Requires supports
- Support removal damages threads
- Not recommended

#### Female (Internal) Threads

**Option 1: Vertical Hole-Up**
```
  ┌──────────┐
  │   ╲  ╱   │ ← Threads face up
  │    \/    │
  │    /\    │
  │   ╱  ╲   │
  └──────────┘
  ▔▔▔▔▔▔▔▔▔▔▔▔ ← Bed
```

**Advantages:**
- No supports needed (bridge-able)
- Clean thread surfaces

**Disadvantages:**
- First layer bridging critical
- May sag slightly

**Option 2: Vertical Hole-Down**
```
  ┌──────────┐
  │   ╲  ╱   │
  │    \/    │ ← Threads face down
  │          │
  └──────────┘
  ▔▔▔▔▔▔▔▔▔▔▔▔ ← Bed
```

**Advantages:**
- Perfect first layer
- Most accurate dimensions

**Disadvantages:**
- Requires supports in hole
- Support removal damages threads
- Not recommended unless unavoidable

### Quality Troubleshooting

#### Stringing Between Segments

**Symptom:** Fine strands of plastic between thread segments

**Solutions:**
- Increase retraction distance (+0.5-1mm)
- Decrease nozzle temperature (-5-10°C)
- Enable "Wipe" feature in slicer
- Decrease print speed for travels
- Manually clean with exacto knife after printing

#### Layer Misalignment

**Symptom:** Visible layer shifts or wobble in threads

**Solutions:**
- Tighten belts
- Check mechanical components
- Reduce print speed
- Add Z-hop for travels
- Verify frame is square

#### Elephants Foot

**Symptom:** First layer wider than rest, affects male thread diameter

**Solutions:**
- Enable "Elephant Foot Compensation" (0.1-0.2mm)
- Adjust bed level (slightly higher)
- Reduce first layer flow (-5%)
- Increase first layer height
- Use brim instead of raft

#### Warping

**Symptom:** Parts curling/lifting from bed

**Solutions:**
- Increase bed temperature (+10°C)
- Add brim or raft
- Use glue stick or adhesive
- Reduce cooling for first layers
- Use enclosure (ABS)

#### Thread Surface Roughness

**Symptom:** Rough, bumpy thread surfaces

**Solutions:**
- Decrease layer height (0.15mm → 0.12mm)
- Calibrate extrusion multiplier
- Check filament quality
- Dry filament if hygroscopic
- Reduce speed for external perimeters

---

## Troubleshooting

### Add-In Issues

#### "Failed to load add-in"

**Causes:**
- Incorrect folder structure
- Python path issues
- Fusion 360 version compatibility

**Solutions:**
1. Verify folder structure matches documentation
2. Check Python error in Scripts/Add-Ins dialog
3. Try reinstalling add-in
4. Update Fusion 360 to latest version

#### "Command not appearing in UI"

**Causes:**
- Add-in not running
- UI elements not created
- Workspace not correct

**Solutions:**
1. Open Scripts/Add-Ins dialog
2. Verify add-in shows "Running" status
3. Switch to CREATE workspace
4. Look in SOLID tab → Thread panel
5. Restart Fusion 360

#### "Cannot select faces"

**Causes:**
- Selection filter not working
- Face type incorrect

**Solutions:**
1. Ensure face is cylindrical (not planar or other)
2. Try selecting from different angle
3. Check face is not part of read-only component
4. Verify face is in active design

### Generation Issues

#### "Face validation failed"

**Causes:**
- Male/female faces swapped
- Diameters incompatible
- Axes not parallel

**Solutions:**
1. Swap male/female selections
2. Verify male diameter < female diameter
3. Check face axes using "Inspect" tool
4. Ensure faces are truly cylindrical

#### "Geometry validation warnings"

**Causes:**
- Thread too small/large
- Insufficient wall thickness
- Thread length too short

**Solutions:**
1. Review warning message carefully
2. Adjust design dimensions if possible
3. Click "Continue anyway" if warnings acceptable
4. Test print before scaling up

### Print Quality Issues

#### Threads too tight

**Immediate Fix:**
- Sand male thread crests with 400+ grit sandpaper
- File high spots carefully
- Use dry lubricant (PTFE spray)

**Next Print:**
- Increase tolerance (C25 → C30)
- Calibrate printer:
  - Check flow rate (reduce 2-5%)
  - Verify dimensional accuracy (print calibration cube)
  - Check belt tension

#### Threads too loose

**Immediate Fix:**
- Add thin tape to male thread
- Apply thread lock compound
- Consider redesigning with tighter tolerance

**Next Print:**
- Decrease tolerance (C25 → C20)
- Calibrate printer:
  - Check flow rate (increase 2-5%)
  - Verify no under-extrusion
  - Check nozzle size matches slicer

#### Threads not engaging / cross-threading

**Causes:**
- Segments misaligned
- Chamfers missing/damaged
- Dimensional inaccuracy

**Solutions:**
1. Verify segments at correct angles (0°, 120°, 240°)
2. Check chamfers are intact
3. Ensure both parts printed successfully
4. Try rotating parts to find engagement
5. Reprint with increased clearance

#### No "click" feeling

**Causes:**
- Alignment stops not generated
- Stops too subtle
- Tolerance too loose

**Solutions:**
1. Verify stops were enabled during generation
2. Increase stop prominence (requires code edit)
3. Reduce tolerance for tighter fit
4. May need design iteration

---

## Advanced Techniques

### Custom Profiles

(Future feature - requires code modification)

To create custom thread profile:

1. Edit `lib/thread_profiles.py`
2. Create new profile class inheriting from `ThreadProfile`
3. Implement `get_profile_points()` method
4. Add to profile dropdown in command UI

### Batch Generation

To create multiple thread pairs:

1. Model all components first
2. Run add-in for each pair
3. Consider creating Fusion 360 script to loop

### Parametric Thread Families

To create adjustable thread designs:

1. Use User Parameters for key dimensions
2. Drive face dimensions from parameters
3. Regenerate threads after parameter changes
4. Save as template

### Integration with Assemblies

Best practices:

1. Create threads in separate components
2. Use rigid joints for assembly
3. Animate rotation to verify engagement
4. Use Interference Analysis to check clearances

---

## FAQ

### General Questions

**Q: Can I use this for metal threads?**
A: The add-in is optimized for 3D printing, but the geometry is valid for CNC as well. You may need to adjust tolerances.

**Q: Does this work with imperial (inch) units?**
A: Currently metric only. Convert your design to mm.

**Q: Can I create double-start (2-start) threads?**
A: Not in current version. Future releases will support 2-start, 4-start, 5-start.

**Q: Why segmented instead of continuous?**
A: Segmented threads print better vertically and provide defined engagement points. For continuous threads, use the XML generators instead.

### Technical Questions

**Q: What's the difference between pitch and lead?**
A: Pitch is the distance between adjacent threads. Lead is axial travel per revolution. For triple-start: Lead = 3 × Pitch.

**Q: Why does it suggest different tolerances for different sizes?**
A: Larger threads accumulate more dimensional error, need more clearance. Printer accuracy is relatively constant, so percentage error increases with size.

**Q: Can I edit the threads after generation?**
A: Yes, threads are regular Fusion 360 features. Edit as needed, but may break parametric relationships.

**Q: How do I know if my helix angle is too steep?**
A: Calculate: tan(angle) = Lead / (π × pitch_diameter). Keep < 10° from horizontal for best printability.

### Printing Questions

**Q: Do I need supports for segmented threads?**
A: Usually no for vertical orientation. Segmented design minimizes overhangs.

**Q: What if my printer can't handle 60° segments?**
A: Reduce segment arc to 45° or 30° for easier printing.

**Q: Best material for functional threads?**
A: PETG is recommended - strong, slight flex, low friction, good layer adhesion.

**Q: Can I print threads in vase mode?**
A: No, threads require solid walls. Use normal slicing with multiple perimeters.

### Troubleshooting Questions

**Q: Threads print fine but don't fit - why?**
A: Most common: printer calibration. Print a calibration cube and verify dimensions. Adjust flow rate or tolerance.

**Q: Male thread too loose in female - how to fix without reprinting?**
A: Add thin tape (painter's tape, kapton tape) to male thread. Or apply thread lock compound.

**Q: Thread broke during use - how to strengthen?**
A: Increase wall thickness, use more perimeters, switch to PETG, increase thread length (more engagement), reduce tolerances (tighter fit shares load better).

**Q: How do I remove support material from inside female threads?**
A: Avoid needing supports - print hole-up. If unavoidable, use breakaway support material and remove carefully with picks.

---

## Support and Resources

### Documentation

- This guide: Full reference
- README.md: Quick start and overview
- Code comments: Technical implementation details

### Community

- GitHub Issues: Report bugs and request features
- Discussions: Ask questions and share designs
- Pull Requests: Contribute improvements

### Related Projects

- Fusion360_Threads XML Generators: For standard continuous threads
- Manual Segmented Threads Tutorial: Manual creation process this add-in automates

---

**Document Version:** 1.0
**Last Updated:** January 2025
**Add-In Version:** 1.0.0 (Alpha)

