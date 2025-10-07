# Thread Angles Explained: Understanding Print Overhangs

## ⚠️ Common Confusion: THREE Different "Angles"

When working with 3D-printed threads, there are **three different angle measurements**:

### 1. Thread Flank Angle (XML "Angle" Parameter)
- The **included angle** between the two thread flanks in cross-section
- Specified in the XML `<Angle>` element (e.g., 60° for V-threads)
- This is what the thread profile looks like if you cut it perpendicular to the axis

### 2. Helix Angle (Thread Spiral Angle)
- How steeply the thread spirals up the cylinder
- Calculated as: `arctan(Pitch / (π × Diameter))`
- **Almost always negligible!** Typical values: 2-7° from horizontal
- Even triple-start threads (faster spiral) are only ~7° from horizontal

### 3. Effective Overhang Angle (What REALLY Matters for Printing!)
- The angle the printer nozzle sees as it prints the thread flank wrapping around
- Approximately equal to **half the included angle** at the steepest points
- **This is what determines printability**
- **FDM rule: Keep under 45° from vertical**

---

## 📐 Visual Explanation

### 60° V-Thread (Excellent for Printing!)

```
         Thread Profile View

              VERTICAL
                 ↑
                 │
            ╱    │    ╲
           ╱ 30° │ 30° ╲
          ╱      │      ╲
         ╱   60° Included  ╲
        ╱      Angle       ╲
       ╱─────────────────────╲
      ════════════════════════  ← Build Plate
```

**Key Measurements:**
- **XML Angle**: 60° (included angle between flanks)
- **Overhang from vertical**: 30° on each side
- **Overhang from horizontal**: 60°
- **Printability**: ✅ Excellent (30° << 45°)

### 30° SSR Thread (Outstanding for Printing!)

```
         Thread Profile View

              VERTICAL
                 │
             ╱   │   ╲
            ╱15° │ 15°╲
           ╱     │     ╲
          ╱  30° Included ╲
         ╱       Angle     ╲
        ╱───────────────────╲
       ════════════════════════  ← Build Plate
```

**Key Measurements:**
- **XML Angle**: 30° (included angle)
- **Overhang from vertical**: 15° on each side
- **Overhang from horizontal**: 75°
- **Printability**: ✅✅ Outstanding (15° << 45°)

---

## 📊 All Thread Profiles - Overhang Analysis

| Thread Type | XML Angle | Flank Angle from Vertical | Overhang Rating | Printable? |
|-------------|-----------|---------------------------|----------------|------------|
| **Standard Metric** | 60° | 30° | Good | ✅ Yes (supports may help) |
| **V Small/Large (Traditional)** | 60° | 30° | Good | ✅ Yes |
| **SSR Small/Medium/Large** | 30° | 15° | **Excellent** | ✅✅ Yes! |
| **Triple-Start** | 60° | 30° | Good | ✅ Yes |
| **Buttress 45°** | 45° | ~22.5°* | Very Good | ✅ Yes |
| **Trapezoid (Custom)** | 25° | 12.5° | **Outstanding** | ✅✅ Yes! |

*Buttress has asymmetric flanks - one side steeper, one more vertical

---

## 🎯 Quick Reference: Printability Guide

### Overhang Angle (from vertical)

```
      VERTICAL (Z-axis)
           ↑
           │
           │  0° = Vertical wall ✅✅✅ Perfect
           │
          ╱   15° ✅✅ Outstanding (SSR threads)
         ╱
        ╱     25° ✅✅ Excellent (Trapezoid)
       ╱
      ╱       30° ✅ Good (V-threads, Triple-start)
     ╱
    ╱         35° ✅ Acceptable (approaching limit)
   ╱
  ╱           40° ⚠️ Caution (near limit)
 ╱
╱             45° ⚠️⚠️ FDM LIMIT (maximum recommended)

              50° ❌ Problematic (drooping/sagging)

              60° ❌❌ Requires supports

              90° ❌❌❌ Horizontal (impossible without support)
```

### Interpretation

- **0-20° from vertical**: Outstanding - prints perfectly
- **20-30° from vertical**: Excellent - reliable printing
- **30-40° from vertical**: Good - works well on most printers
- **40-45° from vertical**: Acceptable - may need tuning
- **45°+ from vertical**: Problematic - requires supports or special techniques

---

## 🔬 Calculating Overhang from Thread Angle

### Formula

For symmetric V-threads or trapezoid threads:

```
Overhang Angle (from vertical) = (Thread Included Angle) ÷ 2
```

**Examples:**
- 60° V-thread: 60° ÷ 2 = **30° overhang**
- 30° SSR thread: 30° ÷ 2 = **15° overhang**
- 50° thread: 50° ÷ 2 = **25° overhang**

### Why This Works

The thread profile is symmetric, so the included angle is split equally between the two flanks. Each flank deviates from vertical by half the included angle.

---

## 💡 Optimizing for Minimal Overhang

### Strategy 1: Use SSR Threads (Recommended)

**Already optimized!**
- 30° XML angle = 15° overhang
- Best balance of printability and strength
- No special tuning needed

### Strategy 2: Create Custom Trapezoid Threads

For even gentler overhangs:

```python
# Edit generators/trapezoid_threads.py

TrapezoidThread(
    TRAPEZOID_MAP,
    offsets=[0.15, 0.20, 0.25, 0.30, 0.40],
    flank_angle=20.0,  # ← Change this (from vertical)
    thread_depth_ratio=0.30,
)
```

**Flank angle options:**
- `flank_angle=15.0` → 15° overhang (same as SSR)
- `flank_angle=20.0` → 20° overhang (very gentle)
- `flank_angle=25.0` → 25° overhang (gentle, good strength)
- `flank_angle=30.0` → 30° overhang (standard V-thread equivalent)

### Strategy 3: Modify Existing Generators

You can adjust any generator's angle parameter:

**Example - Make even gentler SSR threads:**

```python
# In generators/ssr_threads.py

LARGE_SSR_PROFILE = ThreadTypeDefinition(
    # ...
    profile=SelfSupportingRounded(
        LARGE_SSR_MAP,
        offsets=[0.20, 0.25, 0.30, 0.35, 0.40, 0.50],
        flank_angle=25.0,  # ← Changed from 30.0
        thread_depth_ratio=0.35,
        # ...
    ),
)
```

This creates: 25° included angle = **12.5° overhang from vertical**

---

## 🧪 Practical Testing

### Test Print Recommendations

1. **Start with SSR threads** (15° overhang) - excellent baseline
2. **Print at various orientations** to see actual overhang behavior
3. **Check toolpath in slicer** - shows actual printed angle
4. **Compare different thread types** side-by-side

### Slicer Preview

Most slicers show overhang visualization:
- **Green/Blue**: Good overhang angle
- **Yellow/Orange**: Moderate overhang
- **Red**: Problematic overhang (>45°)

Use this to verify thread printability before committing to a long print.

---

## 🎨 Advanced Technique: Z-Scaling for Easier Printing

### The Discovery

**Vertically stretching (Z-scaling) threaded parts makes them MUCH easier to print!**

When you scale a thread vertically (Z-axis only):
- Diameter stays the same ✓
- Thread pitch INCREASES (threads spread farther apart)
- Thread flank angle becomes **gentler** (closer to vertical)
- Each thread layer has more material underneath it
- Overhangs become much easier for the printer

### How It Works

**Original M20 × 2.5mm thread:**
```
Pitch = 2.5mm
Thread depth = ~1.1mm
Material between threads = 1.4mm
```

**Z-scaled 1.5× (stretch vertically):**
```
Pitch = 2.5 × 1.5 = 3.75mm
Thread depth = ~1.1mm (unchanged)
Material between threads = 2.65mm (90% more support!)
```

The thread teeth become **wider** and **more gradual**, giving each layer much more support.

### Practical Application

**Method 1: Scale in Slicer (Easiest)**
```
In PrusaSlicer/Cura/etc:
1. Import threaded STL
2. Set scale: X=100%, Y=100%, Z=125% (1.25× stretch)
3. Slice and print
```

**Method 2: Scale in Fusion 360**
```
1. Apply thread in Fusion 360
2. Select the threaded body
3. Modify → Scale
4. Non-uniform scale: Z-axis = 1.25×
5. Export STL
```

### Recommended Scaling Factors

| Thread Type | Difficulty | Recommended Z-Scale | Result |
|------------|------------|-------------------|---------|
| **V-threads (60°)** | Moderate | 1.25× to 1.5× | Easy printing |
| **Triple-start** | Steeper spiral | 1.5× to 2.0× | Much easier |
| **SSR threads** | Already easy | 1.0× (no scaling needed) | Perfect as-is |
| **Buttress/Trapezoid** | Already easy | 1.0× to 1.25× | Minor improvement |

### Important Notes

⚠️ **Mechanical Compatibility:**
- Z-scaled threads will still *mate* with standard threads
- They'll just have a coarser fit (fewer threads engaged)
- For functional parts, both male and female should use same scale
- For print-in-place parts, this is perfect!

✅ **When to Use Z-Scaling:**
- Print-in-place designs (bottle caps, enclosures)
- Prototyping and fitment testing
- Difficult-to-print overhangs on your specific printer
- When you want faster, more reliable prints

❌ **When NOT to Use Z-Scaling:**
- Parts that must mate with metal standard threads
- Precision applications requiring exact pitch
- When strength/thread engagement is critical

### Visual Comparison

```
Standard M20 × 2.5mm:          Z-Scaled 1.5× (M20 × 3.75mm effective):

    ╱╲  ╱╲  ╱╲  ╱╲                  ╱  ╲    ╱  ╲    ╱  ╲
   ╱  ╲╱  ╲╱  ╲╱  ╲                ╱    ╲  ╱    ╲  ╱    ╲
  ════════════════════            ════════════════════════

  Tight spacing                   Wider, gentler slopes
  Steeper angles                  More support material
  More challenging                Easier to print!
```

---

## ✅ Summary

**You're already using excellent overhangs!**

- ✅ **Traditional V-threads**: 30° overhang - good
- ✅ **SSR threads**: 15° overhang - excellent (recommended!)
- ✅ **Triple-start**: 30° overhang - good
- ✅ **New Trapezoid**: 25° overhang - excellent

**The 60° you see in XML is NOT the overhang angle** - it's the included angle between flanks. The actual overhang for 60° V-threads is only 30°, which is well within the 45° FDM printing limit.

**For absolute best printability with minimal overhang**, use:
1. SSR threads (already 15° - optimal!)
2. Custom trapezoid with 20-25° flank angle (12.5° overhang)

Both print beautifully without supports!
