# Thread Profile Comparison Guide

## 🎯 Complete Thread System Overview

We have **7 distinct thread systems**, each optimized for different printing orientations and use cases.

---

## 📊 Quick Comparison Table

| Thread System | Print Orient. | Depth | Pitch | Helix Angle | Wall Thickness | Best For |
|--------------|---------------|-------|-------|-------------|----------------|----------|
| **Traditional V** | Any | Deep (0.65P) | Standard | 2-4° | Thick (50%+) | Standard compatibility |
| **Traditional Buttress** | Any | Deep (0.65P) | Standard | 2-4° | Thick (50%+) | Axial loads |
| **SSR** | Vertical | Medium (0.35P) | Standard | 2-4° | Medium (35%) | Support-free |
| **Trapezoid** | Vertical | Shallow (0.30P) | Standard | 2-4° | Thin (30%) | Gentle angles |
| **Vertical-Optimized** | Vertical | Ultra-shallow (25% D) | 1.5× | 3-6° | Ultra-thin (25%) | Thin walls |
| **High-Helix ACME** | Vertical | Ultra-shallow (20% D) | Standard | **20-30°** | Ultra-thin (20%) | Maximum helix |
| **Horizontal-Flat** | **Horizontal** | **Ultra-shallow (15% D)** | 2× | N/A | **Ultra-thin (15%)** | **Max strength** |

**Legend:**
- `P` = Pitch
- `D` = Diameter
- Wall thickness = % of diameter needed

---

## 🔍 Detailed Profiles

### 1. Traditional V-Threads
**File:** `generators/traditional_threads.py`

```
Profile:  ╱  ╲
         ╱ 60°╲
        ╱______╲
```

**Characteristics:**
- Flank angle: 60° included (30° each side)
- Depth formula: `H = 0.866 × Pitch` (standard metric)
- Sizes: 2-60mm

**When to use:**
- Need metric standard compatibility
- Interfacing with metal parts
- Not worried about wall thickness
- General-purpose threading

**Pros:** Standard, compatible
**Cons:** Deep threads, thick walls needed

---

### 2. Traditional Buttress
**File:** `generators/traditional_threads.py`

```
Profile:  │ ╲
         │45°╲
        │_____╲
```

**Characteristics:**
- Asymmetric: One steep side (load), one shallow
- Flank angle: 45° on trailing edge
- Sizes: 12-63mm

**When to use:**
- Jar lids, containers (downward load)
- One-way force applications
- Valve stems

**Pros:** Excellent for axial loads
**Cons:** Still deep threads

---

### 3. SSR (Self-Supporting Rounded)
**File:** `generators/ssr_threads.py`

```
Profile:  ╱  ╲
         ╱30° ╲   (conceptually rounded)
        ╱______╲
```

**Characteristics:**
- Flank angle: 30° included (15° each side)
- Depth: 0.35 × Pitch (shallower)
- Sizes: 10-60mm (3 ranges)

**When to use:**
- Support-free vertical printing
- Bottles, containers
- Gradual overhangs desired

**Pros:** Shallow angles, no supports
**Cons:** Still pitch-based depth

---

### 4. Trapezoid
**File:** `generators/trapezoid_threads.py`

```
Profile:  ╱  ╲
         ╱25° ╲   (ACME-style)
        ╱______╲
```

**Characteristics:**
- Flank angle: 25° from vertical
- Depth: 0.30 × Pitch
- Sizes: 10-60mm

**When to use:**
- Lead screws
- Power transmission
- Very shallow angles needed

**Pros:** Minimal overhang
**Cons:** Still pitch-dependent depth

---

### 5. Vertical-Optimized ⭐ NEW
**File:** `generators/vertical_threads.py`

```
Profile:  ╱  ╲      SHALLOW!
         ╱    ╲
        ╱______╲
```

**Revolutionary Feature: DEPTH BASED ON DIAMETER, NOT PITCH!**

**Characteristics:**
- Depth: **25% of DIAMETER** (not pitch!)
- Pitch: 1.5× standard (more spacing)
- Sizes: 10-60mm (V and Buttress variants)

**Example (M40):**
- Depth: 10mm (40 × 0.25)
- Min wall: ~3-4mm ✓
- vs Traditional M40: 12mm+ walls needed ❌

**When to use:**
- Thin-walled bottles, jars
- Material savings critical
- Vertical printing
- Easy, reliable printing

**Pros:** Thin walls possible, wide spacing
**Cons:** Not metric-compatible

---

### 6. High-Helix ACME ⭐ NEW
**File:** `generators/high_helix_threads.py`

```
Helix visualization (side view):
       ╱                ← 20-30° angle!
      ╱
     ╱    Much steeper spiral
    ╱
   ╱
```

**Revolutionary Feature: MAXIMUM HELIX ANGLE!**

**Characteristics:**
- Multi-start: 12-28 starts
- Helix angle: **20-30°** (vs 2-7° standard)
- Depth: 20% of diameter
- ACME-style: 29° flank angle

**Example (M20):**
- 15-start × 1.5mm = 22.5mm lead
- Helix: 24° (vs 2.3° standard)
- Much easier vertical printing!

**When to use:**
- Vertical printing optimization
- Maximum helix angle needed
- Thin walls + easy printing

**Pros:** Best helix achievable, thin walls
**Cons:** Many starts = continuous spiral

---

### 7. Horizontal-Flat ⭐⭐ REVOLUTIONARY
**File:** `generators/horizontal_threads.py`

```
Print orientation (looking down):
  ════════════════════  ← Bed
     Cylinder on side
  Threads perpendicular
```

```
Cross-section (ultra-shallow creates "flat"):
   ─ ─ ─  Flat top
  ╱     ╲
 ╱  15%  ╲  ← Ultra-shallow
╱_________╲
 Flat bottom (on bed)
```

**Revolutionary Feature: HORIZONTAL PRINTING WITH FLAT SURFACES!**

**Characteristics:**
- Print: Cylinder **HORIZONTAL** (on side)
- Depth: **15% of diameter** (ultra-shallow)
- Pitch: 2× standard
- Creates virtual "flat top/bottom"

**Example (M40):**
- Depth: 6mm (40 × 0.15)
- Min wall: ~2.5mm ✓
- Layer lines ⊥ to thread = STRONGEST!

**Why this is revolutionary:**
1. **No supports** - flat bottom on bed
2. **Maximum strength** - layers perpendicular to load
3. **"Sticky threads"** - layer texture creates grip
4. **Flat surfaces** - shallow depth becomes flat when horizontal

**When to use:**
- Maximum strength required
- Hand-operated threads (sticky feel)
- Horizontal printing acceptable
- Thin walls + no supports

**Pros:** Strongest, no supports, thin walls, unique feel
**Cons:** Must print horizontally

---

## 🎓 Printing Orientation Guide

### Vertical Printing (Threads Face Up)

**Challenge:** Overhang from helixangle

**Best choices:**
1. **Vertical-Optimized** - Pre-optimized shallow/wide
2. **High-Helix ACME** - Maximum 20-30° helix
3. **SSR** - Support-free design
4. **Trapezoid** - Shallow angles

**How they work:**
- Wide pitch = more material between threads
- Shallow depth = thin walls possible
- Higher helix (if multi-start) = gentler slope

### Horizontal Printing (Cylinder on Side)

**Challenge:** Need flat bottom, strength

**Best choice:**
1. **Horizontal-Flat** - ONLY option designed for this!

**Why it's unique:**
- Ultra-shallow creates flat contact areas
- Bottom 180° sits on bed (no support)
- Layer lines ⊥ to thread axis (strongest)
- Natural grip from layer texture

---

## 📐 Understanding Thread Depth

### Depth Calculation Methods

**Method 1: Pitch-Based (Traditional)**
```python
H = Pitch × 0.866  # Standard metric V-thread
H = Pitch × 0.35   # SSR (shallower)
H = Pitch × 0.30   # Trapezoid (even shallower)
```

**Problem:** Large pitch = deep threads = thick walls needed

**Method 2: Diameter-Based (Modern)** ⭐
```python
H = Diameter × 0.25  # Vertical-Optimized
H = Diameter × 0.20  # High-Helix
H = Diameter × 0.15  # Horizontal-Flat
```

**Advantage:** Depth independent of pitch!
- Can have wide pitch (easy printing)
- With shallow depth (thin walls)
- Best of both worlds!

---

## 🔬 Helix Angle Deep Dive

### What is Helix Angle?

**Formula:** `helix_angle = arctan(Lead / (π × Diameter))`

**Standard single-start:**
- M20 × 2.5mm pitch = 2.5mm lead
- Helix = 2.3° from horizontal
- Almost vertical = severe overhang when printing vertically!

**Triple-start:**
- M20 × 2.5mm × 3 = 7.5mm lead
- Helix = 6.8° from horizontal
- Better, but still almost vertical

**High-Helix (15-start):**
- M20 × 1.5mm × 15 = 22.5mm lead
- Helix = 24° from horizontal ✓
- Much easier to print vertically!

**Why can't we get 70°?**
- Would need: Lead = π × D × tan(70°)
- M20: Need 173mm lead = 86 starts with 2mm pitch
- Physically impossible / impractical

**Practical maximum: 20-30° helix**

---

## 💡 Use Case Decision Tree

### Start Here: What's your primary goal?

**1. Maximum Strength?**
→ **Horizontal-Flat** (layer lines ⊥ to load)

**2. Thin Walls Critical?**
→ **Horizontal-Flat** (15% depth) or **Vertical-Optimized** (25% depth)

**3. Vertical Printing, Easy?**
→ **Vertical-Optimized** (pre-scaled) or **High-Helix** (best helix)

**4. No Support Material?**
→ **Horizontal-Flat** (horizontal) or **SSR** (vertical)

**5. Standard Metric Compatibility?**
→ **Traditional V-Threads**

**6. Axial Loads (Jar Lids)?**
→ **Traditional Buttress** or **Vertical Buttress**

**7. Hand-Operated with Grip?**
→ **Horizontal-Flat** (sticky layer texture)

**8. Lead Screws?**
→ **Trapezoid** or **High-Helix ACME**

---

## ⚠️ Fusion 360 XML Limitations

### What We CAN'T Control:

❌ **Thread profile shape** (square, rounded, flat-topped)
❌ **Crest/root rounding**
❌ **True stop/start for multi-start**
❌ **Number of starts** (workaround: use lead in `<Pitch>`)

### What We CAN Control:

✅ **Major diameter** (outer diameter)
✅ **Pitch diameter** (effective diameter)
✅ **Minor diameter** (root diameter)
✅ **Pitch/Lead** (thread spacing)
✅ **Tolerance classes** (fit)

### Our Workarounds:

1. **"Virtual" flat tops** - Ultra-shallow depth creates flat effect when horizontal
2. **Diameter-based depth** - Decouple depth from pitch
3. **Lead in `<Pitch>`** - Multi-start workaround for Fusion 360

### Segmented/Interrupted Threads

**⚠️ IMPORTANT:** True segmented or interrupted threads (e.g., triple-start with stop/start points) are **IMPOSSIBLE via XML alone**.

**Why:** Fusion 360's XML only defines geometry (diameters, pitch), not spatial distribution. The Thread feature always creates continuous spirals.

**Solution:** Manual workflow in Fusion 360:
1. Apply continuous thread from our XML
2. Use Split Body or Cut features to create interruptions
3. Pattern cuts at desired angles (e.g., 120° for triple-start)

**See:**
- [SEGMENTED_THREADS_LIMITATION.md](SEGMENTED_THREADS_LIMITATION.md) - Technical explanation
- [MANUAL_SEGMENTED_THREADS_TUTORIAL.md](MANUAL_SEGMENTED_THREADS_TUTORIAL.md) - Step-by-step guide

---

## 📚 Summary

We've created **7 specialized thread systems** that maximize what's possible within Fusion 360's XML constraints:

1. **Traditional** - Standard compatibility
2. **SSR** - Support-free vertical
3. **Trapezoid** - Minimal angles
4. **Vertical-Optimized** - Thin walls + vertical
5. **High-Helix** - Maximum helix angle
6. **Horizontal-Flat** - Revolutionary horizontal printing
7. **Triple-Start** - Quick-action (continuous)

Each system is **truly unique** with different depth formulas, pitch strategies, and printing orientations!
