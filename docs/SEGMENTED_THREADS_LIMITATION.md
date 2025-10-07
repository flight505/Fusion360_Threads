# Segmented/Interrupted Thread Limitation

## 🚫 Why True Segmented Threads Are Impossible via XML

This document explains the fundamental limitations of Fusion 360's custom thread XML format and why we cannot create truly segmented or interrupted multi-start threads through XML alone.

---

## The Request: Segmented Triple-Start Threads

**Goal:** Create triple-start threads with "stop/start" mechanism where each of the three thread helices is interrupted, creating segments instead of continuous spirals.

**Desired Pattern:**
```
Top view (looking down cylinder):
    ╱   ╱   ╱   ← Thread segment 1 (0-60°)

  ╱   ╱   ╱     ← Thread segment 2 (120-180°)

╱   ╱   ╱       ← Thread segment 3 (240-300°)

Gaps at: 60-120°, 180-240°, 300-360°
```

**Why This Would Be Useful:**
- Easier vertical printing (segments vs continuous overhang)
- Distinct starting positions
- Visual/functional differentiation
- Potential for stronger layer adhesion

---

## Understanding Fusion 360's Thread XML Format

### What the XML Defines

The Fusion 360 custom thread XML format is **purely declarative of geometry**. It specifies:

```xml
<ThreadType>
  <ThreadSize>
    <Size>20</Size>              <!-- Nominal diameter -->
    <Designation>
      <Pitch>2.5</Pitch>         <!-- Thread spacing -->
      <Thread>
        <MajorDia>20.0</MajorDia>    <!-- Outer diameter -->
        <PitchDia>18.5</PitchDia>    <!-- Middle diameter -->
        <MinorDia>17.0</MinorDia>    <!-- Root diameter -->
      </Thread>
    </Designation>
  </ThreadSize>
</ThreadType>
```

**These values are CONSTANT along the entire thread length.**

### What the XML CANNOT Define

❌ **Axial positioning** - Where thread starts/stops along cylinder axis
❌ **Angular positioning** - Rotation offset or starting angle
❌ **Variable geometry** - Different diameters at different positions
❌ **Interrupted sections** - Gaps or segments
❌ **Spatial distribution** - How thread is distributed in 3D space
❌ **Combination of definitions** - Multiple threads merged together

---

## How Fusion 360 Applies Threads

When you apply a custom thread from XML:

1. **Read Geometry:** Fusion reads Major/Pitch/Minor diameters and Pitch value
2. **Create Helix:** Creates helical path based on pitch
3. **Sweep Profile:** Sweeps V-shaped profile along helix
4. **Apply Continuously:** Applies from start to end of selected edge/face

**The key issue:** Fusion's Thread feature creates a **continuous helical sweep** from start to end. There is no mechanism for:
- Stopping partway through
- Creating gaps
- Starting/stopping at specific angles
- Varying the geometry along the path

---

## Why Our Workarounds Don't Work

### Attempted Workaround 1: Multiple Thread Elements

**Idea:** Create multiple `<Thread>` elements with different classes representing segments and gaps.

```xml
<Thread>
  <Class>SEG1</Class>  <!-- Full thread -->
  <MinorDia>17.0</MinorDia>
</Thread>
<Thread>
  <Class>GAP1</Class>  <!-- Flat (no thread) -->
  <MinorDia>20.0</MinorDia>  <!-- Same as major = flat -->
</Thread>
```

**Why it fails:** Fusion shows these as separate CLASS OPTIONS in the dropdown. User selects ONE, not a combination. All threads use the selected class geometry continuously.

### Attempted Workaround 2: Multiple Designations

**Idea:** Create multiple `<Designation>` elements with different pitches to simulate segments.

**Why it fails:** Same as above - user selects ONE designation. Designations don't combine or alternate.

### Attempted Workaround 3: Variable Pitch

**Idea:** Use very large pitch to create "gaps" between normal pitch sections.

**Why it fails:** Pitch is constant. Even if we could alternate (we can't), it would just create different thread spacing, not true segments.

### Attempted Workaround 4: Depth Gradients

**Idea:** Gradually reduce Minor diameter to create fade-out effect.

**Why it fails:** We can only specify ONE Minor diameter value. It applies constantly along entire thread.

---

## The Fundamental Constraint

**Fusion 360's Thread XML is a GEOMETRY DEFINITION, not a SPATIAL DEFINITION.**

It's like the difference between:
- ❌ "Draw a circle here, stop, draw another circle here" (spatial - what we want)
- ✅ "A circle has radius R" (geometric - what XML provides)

The XML defines WHAT the thread looks like (geometry), but Fusion's Thread feature determines WHERE it appears (always continuous along selected edge).

---

## What IS Possible via XML

While we can't create segmented threads, we CAN optimize the continuous triple-start:

✅ **Shallow depth** - Easier to print (less overhang)
✅ **Optimized pitch** - Balance between helix angle and printability
✅ **Multiple tolerance classes** - Different fits
✅ **Thin wall compatibility** - Diameter-based depth formulas
✅ **Clear documentation** - Understanding what you're getting

**Our current triple-start threads ARE optimized within these constraints.**

---

## Alternative Solutions

### Solution 1: Manual Segmentation in Fusion 360 (RECOMMENDED)

Apply continuous thread from XML, then manually create segments:

**See:** [MANUAL_SEGMENTED_THREADS_TUTORIAL.md](MANUAL_SEGMENTED_THREADS_TUTORIAL.md) for complete step-by-step guide.

**Quick summary:**
1. Apply triple-start thread from our XML
2. Create cutting bodies at desired angles (e.g., 60°, 180°, 300°)
3. Use Split Body or Cut feature to remove sections
4. Result: True segmented thread

**Pros:**
- Achieves exact result you want
- Full control over segment size/position
- Works within Fusion's capabilities

**Cons:**
- Manual process (not automated via XML)
- Requires Fusion 360 modeling skills

### Solution 2: Slicer-Level Interruption

Modify G-code to create intentional gaps:

1. Apply continuous thread from XML
2. Export to STL
3. Slice normally
4. Post-process G-code to add:
   - Extrusion stops at specific angles
   - Travel moves over gaps
   - Resume extrusion

**Pros:**
- Automated (script once, reuse)
- Can create very precise segments

**Cons:**
- Requires G-code knowledge
- Printer/slicer specific
- More complex workflow

### Solution 3: Fusion 360 API/Scripting

Create Fusion 360 script/add-in that:
1. Creates thread geometry programmatically
2. Uses Fusion's modeling API (not XML)
3. Can create interrupted patterns

**Pros:**
- Fully automated
- Perfect control

**Cons:**
- Requires programming (Python/C++)
- Much more complex than XML
- Outside scope of this project

### Solution 4: Accept Continuous, Optimize Everything Else

Focus on making continuous triple-start as printable as possible:
- Shallow depth for thin walls ✓ (done)
- Optimized helix angle ✓ (done)
- Multiple size/tolerance options ✓ (done)
- Clear documentation ✓ (you're reading it!)

**For many use cases, continuous triple-start works fine:**
- Quick-action closures
- Lead screws
- Fast linear motion
- Bottle caps

---

## Technical Deep Dive: Why Multi-Start Needs Workaround

### Standard Metric Thread XML
```xml
<Pitch>2.5</Pitch>  <!-- Pitch = axial advance per revolution -->
```

### Multi-Start Thread XML (Our Workaround)
```xml
<Pitch>7.5</Pitch>  <!-- This is actually LEAD (3 × 2.5mm pitch) -->
```

**Why this workaround exists:**
- Fusion 360 doesn't natively support multi-start in XML
- No `<Starts>` or `<Lead>` element
- We use `<Pitch>` element to specify lead
- Thread geometry calculations use actual pitch (2.5mm)
- This creates correct 3-start appearance

**But:** Fusion still creates ONE continuous helix (not three separate ones we could individually segment).

---

## Summary: The Reality

### ❌ Impossible via XML Alone:
- Segmented/interrupted threads
- Stop/start patterns
- Angular positioning control
- Variable geometry along length

### ✅ Possible via XML:
- Optimized continuous multi-start threads
- Shallow depth for thin walls
- Multiple tolerance classes
- Complete size ranges

### ✅ Possible via Manual Workflow:
- True segmented threads (see tutorial)
- Custom segment patterns
- Any geometric variation you need

---

## Recommendation

**For most users:** Use our optimized continuous triple-start threads. They work well for:
- Quick-action closures (1-2 turns)
- Lead screws
- Fast linear motion

**If you specifically need segments:** Follow the manual tutorial to create them in Fusion 360 after applying the base thread.

**For ultimate control:** Explore Fusion 360 API scripting (advanced).

---

## See Also

- [MANUAL_SEGMENTED_THREADS_TUTORIAL.md](MANUAL_SEGMENTED_THREADS_TUTORIAL.md) - Step-by-step guide
- [THREAD_COMPARISON.md](THREAD_COMPARISON.md) - All thread systems compared
- [triple_start_threads.py](../generators/triple_start_threads.py) - Current implementation

---

## Questions?

**Q: Will you ever support true segmented threads via XML?**
A: No, because Fusion 360's XML format doesn't support it. This is a Fusion limitation, not our implementation choice.

**Q: Can I request Fusion 360 add this feature?**
A: Yes! Submit feedback to Autodesk. More users requesting = higher priority.

**Q: Is the manual workflow difficult?**
A: Not if you're comfortable with basic Fusion 360 modeling. See our tutorial for detailed steps.

**Q: Why not just create the entire thread from scratch in Fusion?**
A: You can! Our XML provides a convenient starting point with correct geometry, but you're free to model threads however you prefer.
