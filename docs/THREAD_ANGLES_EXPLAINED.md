# Thread Angles Explained: XML Angle vs Overhang Angle

## ⚠️ Common Confusion: Two Different "Angles"

When working with thread profiles, there are **two different angle measurements** that are often confused:

### 1. Thread Flank Angle (XML "Angle" Parameter)
- This is the **included angle** between the two thread flanks
- Specified in the XML `<Angle>` element
- **NOT the same as overhang angle!**

### 2. Overhang Angle (What Matters for 3D Printing)
- Measured from **vertical** (Z-axis / build direction)
- This is what determines printability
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
