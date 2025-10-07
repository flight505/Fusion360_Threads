# Manual Segmented Threads Tutorial

## Creating True Segmented Triple-Start Threads in Fusion 360

This tutorial shows how to create segmented (interrupted) triple-start threads by manually editing the continuous thread generated from our XML.

**Time required:** 10-15 minutes
**Skill level:** Intermediate Fusion 360 user
**Prerequisite:** Understanding of basic Fusion 360 modeling tools

---

## Overview

Since Fusion 360's XML cannot create segmented threads directly (see [SEGMENTED_THREADS_LIMITATION.md](SEGMENTED_THREADS_LIMITATION.md)), we use a two-step approach:

1. **Apply continuous triple-start thread** from our XML (automated)
2. **Create interruptions manually** using Fusion 360 modeling tools (manual)

**Result:** True segmented thread with customizable segment positions and sizes.

---

## Step-by-Step Guide

### Part 1: Apply Base Thread

#### Step 1.1: Create Cylinder

1. Create → Create Sketch
2. Select XY plane
3. Sketch → Circle → Center Diameter Circle
4. Set diameter (e.g., 20mm for M20 thread)
5. Finish Sketch
6. Create → Extrude
7. Set height (e.g., 30mm)
8. OK

**Result:** Solid cylinder

#### Step 1.2: Apply Triple-Start Thread

1. Create → Thread
2. Select circular edge of cylinder
3. Type: Select "3D-Printed Triple-Start (12-60)"
4. Size: Select your diameter (e.g., 20)
5. Designation: Select desired pitch/tolerance (e.g., M20 × Ph7.5P2.5 - C20)
6. Modeled: ☑ (checked)
7. Full Length: ☑ (checked)
8. OK

**Result:** Continuous triple-start thread on cylinder

---

### Part 2: Create Segmentation

#### Method A: Using Split Body (Recommended for Beginners)

**Goal:** Create 3 thread segments of 60° each, separated by 60° gaps

**Step 2A.1: Create Cutting Plane Sketch**

1. Create → Create Sketch
2. Select top face of cylinder
3. Sketch → Line
4. Draw line from center through edge at 60° angle
   - Use angle dimension constraint
   - Angle: 60° from horizontal
5. Draw second line at 120° from first (180° total)
6. Draw third line at 240° total
7. Finish Sketch

**Step 2A.2: Extrude Cutting Surfaces**

1. Create → Extrude
2. Select first line
3. Direction: Symmetric
4. Distance: Slightly more than cylinder height (e.g., 35mm)
5. Operation: New Body
6. OK
7. Repeat for other two lines

**Result:** Three cutting planes intersecting cylinder

**Step 2A.3: Split the Thread**

1. Modify → Split Body
2. Body to Split: Select threaded cylinder
3. Splitting Tool: Select all three cutting planes
4. OK

**Result:** Cylinder split into 6 segments (3 with threads, 3 gaps)

**Step 2A.4: Remove Unwanted Segments**

1. Select segments you want to remove (the gaps)
2. Press Delete or use Remove tool
3. Keep only the 3 threaded segments you want

**Result:** Segmented triple-start thread!

#### Method B: Using Cut Feature (More Control)

**Goal:** Same as Method A, but with more precise control

**Step 2B.1: Create Cutting Body**

1. Create → Create Sketch (on top face)
2. Draw 60° wedge shape:
   - Two radial lines 60° apart
   - Arc connecting them at cylinder radius
3. Finish Sketch
4. Create → Extrude
5. Extrude through entire height
6. Operation: New Body
7. OK

**Step 2B.2: Pattern the Cutting Body**

1. Create → Circular Pattern
2. Objects: Select cutting body
3. Axis: Select cylinder axis (Z-axis)
4. Type: Full
5. Quantity: 3
6. OK

**Result:** Three cutting wedges at 0°, 120°, 240°

**Step 2B.3: Combine and Cut**

1. Modify → Combine
2. Target Body: Threaded cylinder
3. Tool Bodies: All three cutting wedges
4. Operation: Cut
5. OK

**Result:** Segmented triple-start thread!

---

### Part 3: Fine-Tuning

#### Adjust Segment Size

To change segment arc length (e.g., 45° instead of 60°):

1. Edit the cutting sketch
2. Change angle dimensions
3. Update

#### Adjust Gap Size

To change gap size:
- Larger gaps: Increase cutting wedge angle
- Smaller gaps: Decrease cutting wedge angle

#### Offset Segment Positions

To rotate where segments start:

1. Edit initial cutting sketch
2. Add angle offset to all lines
3. Update

**Example:** Start at 30° instead of 0°
- Line 1: 30°
- Line 2: 150° (120° + 30°)
- Line 3: 270° (240° + 30°)

---

## Advanced Techniques

### Creating Asymmetric Segments

Different segment sizes:
- Segment 1: 70° (0-70°)
- Segment 2: 50° (130-180°)
- Segment 3: 60° (240-300°)

**How:** Create custom cutting pattern instead of circular pattern

### Gradual Fade-Out

Create segments that fade to nothing:

1. Create thread as normal
2. Use Loft or Sweep to create transitional geometry
3. Combine/Cut to create smooth transitions

### Spiral Segments

Create segments that don't align radially:

1. Create helical cutting path (Create → Helix)
2. Use as sweep path for cutting body
3. Results in spiral gap pattern

---

## Troubleshooting

### Issue: Thread Disappears After Split

**Cause:** Thread feature may become broken after body modification

**Solution:**
1. Before splitting: Right-click Thread feature → Create Mesh
2. This converts thread to mesh geometry (can't be edited)
3. Then perform splitting operations

### Issue: Gaps Not Clean

**Cause:** Cutting bodies not extending fully through cylinder

**Solution:**
- Make cutting bodies taller than cylinder
- Ensure cutting direction is perpendicular

### Issue: Lost Thread Detail

**Cause:** Mesh resolution too low

**Solution:**
1. Right-click Thread feature → Mesh Settings
2. Increase resolution (smaller facet size)
3. Regenerate

---

## Tips for 3D Printing Segmented Threads

### Orientation

**Vertical (Recommended for Segmented):**
- Segments create natural support points
- Gaps prevent continuous overhang
- Easier than continuous spiral

**Horizontal:**
- Segments align with layers
- Very strong
- May need supports for gaps

### Print Settings

**Layer Height:** 0.12-0.15mm (for smooth segments)
**Extrusion Width:** 0.4-0.45mm
**Speeds:** 30-40mm/s for threads
**Support:** Only if printing horizontally

### Segment Design for Printing

**Good segment sizes:**
- 45-60° segments: Easy to print
- 30° minimum: Smaller gets difficult
- 90° maximum: Larger reduces benefit

**Gap recommendations:**
- 30-60° gaps: Creates clear stops
- Smaller gaps may close during printing
- Larger gaps waste material

---

## Example Projects

### Project 1: Quick-Action Bottle Cap

**Goal:** 3 segments, 1/3 turn to open/close

**Specs:**
- M40 diameter
- 3 segments of 60° each
- 60° gaps
- Print vertically

**Result:** Twists on/off in 120° rotation

### Project 2: Bayonet Mount

**Goal:** Short segments for quick connect

**Specs:**
- M30 diameter
- 3 segments of 30° each
- 90° gaps
- Print horizontally for strength

**Result:** Push and 1/4 turn to lock

### Project 3: Positioning Thread

**Goal:** Distinct click positions

**Specs:**
- M20 diameter
- 3 segments of 45° each
- 75° gaps
- Add detent balls in gaps

**Result:** Ratcheting thread with defined positions

---

## Workflow Summary

**Quick Reference:**

1. ✓ Create cylinder
2. ✓ Apply triple-start thread (our XML)
3. ✓ Create cutting pattern (sketch)
4. ✓ Extrude cutting bodies
5. ✓ Split or Cut thread body
6. ✓ Remove unwanted segments
7. ✓ Export for printing

**Time:** ~10 minutes once familiar

---

## Saving as Template

To reuse this workflow:

1. Create segmented thread as above
2. File → Save As Template
3. Name: "Segmented Triple-Start M20"
4. Next time: Insert → Insert Derived
5. Adjust diameter/segments as needed

---

## Alternative: Fusion 360 Scripts

For frequent use, consider creating a Fusion 360 script:

**Resources:**
- Fusion 360 API documentation
- Python scripting examples
- Community forums

**Script would:**
1. Prompt for: diameter, segments, gaps
2. Automatically create cutting pattern
3. Apply splits/cuts
4. Export result

**Benefit:** One-click segmented threads

---

## See Also

- [SEGMENTED_THREADS_LIMITATION.md](SEGMENTED_THREADS_LIMITATION.md) - Why XML can't do this
- [THREAD_COMPARISON.md](THREAD_COMPARISON.md) - All thread types
- [triple_start_threads.py](../generators/triple_start_threads.py) - XML generator

---

## Questions?

**Q: Can this be automated?**
A: Not via XML, but yes via Fusion 360 API scripting.

**Q: Will this work with other thread types?**
A: Yes! Same technique applies to any thread type.

**Q: What about 4-start, 5-start, etc.?**
A: Absolutely. Just adjust cutting pattern angles accordingly:
- 4-start: 90° spacing (360°/4)
- 5-start: 72° spacing (360°/5)
- 6-start: 60° spacing (360°/6)

**Q: Can I sell parts made with this technique?**
A: Yes, these are your designs. Our XML is open-source (no restrictions).

**Q: How strong are segmented threads?**
A: Slightly weaker than continuous (fewer thread engagement points), but adequate for most applications. Test before critical use.
