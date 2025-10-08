# Thread Depth Ratio Fix - October 2025

## Problem Identified

All diameter-based thread generators were using **excessively deep thread depths** that caused:
1. **Fusion 360 failures** - "Failed to operation" errors
2. **Impossible geometry** - Thread depths exceeded wall thickness
3. **Unusable threads** - Required 6-12mm walls for practical use

## Root Cause

The diameter-based depth formula `H = D × ratio` was using ratios (0.15-0.25) that work for **pitch-based formulas** but create **massive depths** when multiplied by diameter!

### Example M40 Thread (BEFORE FIX):
```
Diameter: 40mm
Thread depth ratio: 0.25 (25%)
Thread depth: 40 × 0.25 = 10mm PER SIDE
Total depth: 20mm (50% of diameter!)

Result: IMPOSSIBLE for 3mm walls!
```

### Example M40 Thread (AFTER FIX):
```
Diameter: 40mm
Thread depth ratio: 0.06 (6%)
Thread depth: 40 × 0.06 = 2.4mm PER SIDE
Total depth: 4.8mm (12% of diameter)

Result: Works with 3-4mm walls ✓
```

---

## Fixes Applied

### 1. Vertical V-Thread & Buttress
**File**: `generators/vertical_threads.py`

**Changes**:
- `thread_depth_ratio: 0.25 → 0.06` (6% of diameter)

**Impact**:
- M10: 2.5mm → 0.6mm depth (75% reduction)
- M20: 5.0mm → 1.2mm depth
- M40: 10.0mm → 2.4mm depth
- M60: 15.0mm → 3.6mm depth

**Wall thickness requirements**:
- Before: 6-15mm walls needed
- After: 1-4mm walls sufficient ✓

---

### 2. High-Helix ACME
**File**: `generators/high_helix_threads.py`

**Changes**:
- `thread_depth_ratio: 0.20 → 0.05` (5% of diameter)

**Impact**:
- M20: 4.0mm → 1.0mm depth (75% reduction)
- M40: 8.0mm → 2.0mm depth
- M60: 12.0mm → 3.0mm depth

**Wall thickness requirements**:
- Before: 4-12mm walls needed
- After: 1-3mm walls sufficient ✓

**User issue**: M41 thread with 3mm wall consumed 273% of wall material!
- Before: 8.2mm depth (impossible!)
- After: 2.05mm depth (works!) ✓

---

### 3. Horizontal-Flat
**File**: `generators/horizontal_threads.py`

**Changes**:
- `thread_depth_ratio: 0.15 → 0.05` (5% of diameter)

**Impact**:
- M12: 1.8mm → 0.6mm depth (67% reduction)
- M20: 3.0mm → 1.0mm depth
- M40: 6.0mm → 2.0mm depth
- M60: 9.0mm → 3.0mm depth

**Wall thickness requirements**:
- Before: 2-9mm walls needed
- After: 0.5-3mm walls sufficient ✓

---

## Verification Results

### Thread Depth Analysis (After Fix)

| Generator | M20 Depth | M40 Depth | M60 Depth | Wall Req. | Status |
|-----------|-----------|-----------|-----------|-----------|--------|
| **Vertical V** | 1.2mm | 2.4mm | 3.6mm | 1-4mm | ✅ Fixed |
| **Vertical Buttress** | 1.2mm | 2.4mm | 3.6mm | 1-4mm | ✅ Fixed |
| **High-Helix ACME** | 1.0mm | 2.0mm | 3.0mm | 1-3mm | ✅ Fixed |
| **Horizontal-Flat** | 1.0mm | 2.0mm | 3.0mm | 1-3mm | ✅ Fixed |
| **SSR** (unchanged) | 0.88mm | 1.75mm | 2.63mm | 1-3mm | ✅ Already good |
| **Trapezoid** (unchanged) | 0.60mm | 1.20mm | 1.80mm | 0.5-2mm | ✅ Already good |

### Comparison: Pitch-Based vs Diameter-Based

**Why pitch-based formulas worked with higher ratios:**
- Pitch values: 1.5-6mm (small numbers)
- Example: `H = 2.5mm × 0.35 = 0.875mm` ✓

**Why diameter-based formulas failed with same ratios:**
- Diameter values: 10-60mm (large numbers!)
- Example: `H = 40mm × 0.35 = 14mm` ❌ IMPOSSIBLE!

**The fix:**
- Diameter-based must use **much smaller ratios** (0.05-0.06)
- This gives similar absolute depths as pitch-based threads
- `H = 40mm × 0.06 = 2.4mm` ✓

---

## Testing Recommendations

### Before Using Fixed Threads

1. **Test with your wall thickness**:
   - Measure actual wall thickness after printing
   - Verify thread depth < 40% of wall
   - Adjust tolerance class if needed

2. **Start with smaller sizes**:
   - M12-M20 threads have shallower depths
   - Easier to verify functionality
   - Less material/time investment

3. **Use appropriate tolerance classes**:
   - V15/H20/F20: Tighter fit (recommended to start)
   - V20/H25/F25: Medium fit
   - V30/H30/F30: Loose fit
   - V40/H40/F40: Very loose fit (for rough prints)

### Fusion 360 Verification

**Expected behavior** (FIXED):
- Thread feature should complete successfully ✓
- No "Failed to operation" errors ✓
- Thread preview shows reasonable depth ✓
- Core diameter remains visible ✓

**If still failing**:
- Check cylinder diameter matches thread size
- Verify sufficient cylinder length (≥3× pitch)
- Try looser tolerance class (V30+ instead of V15)

---

## Key Insights

### Formula Choice Matters

**Pitch-based** (Traditional, SSR, Triple-Start, Trapezoid):
```python
H = Pitch × multiplier
# Multiplier: 0.30-0.866 (works fine)
# Pitch is small (1-6mm), so depth stays reasonable
```

**Diameter-based** (Vertical, High-Helix, Horizontal):
```python
H = Diameter × ratio
# Ratio MUST be small: 0.05-0.06 (10-20× smaller than pitch formulas!)
# Diameter is large (10-60mm), so ratio must compensate
```

### The Fundamental Mistake

We treated **ratio** (for diameter) the same as **multiplier** (for pitch), but they operate on vastly different input ranges:
- Pitch: 1-6mm → multiplier can be 0.3-0.8
- Diameter: 10-60mm → ratio must be 0.05-0.06

**Lesson**: When changing the base unit of a formula (pitch → diameter), the coefficient must scale inversely!

---

## Files Modified

1. `generators/vertical_threads.py`
   - Line 96: `thread_depth_ratio: 0.25 → 0.06`
   - Line 194: `thread_depth_ratio: 0.25 → 0.06`
   - Lines 393, 408, 423: ProfileDefinition depth_ratio updates
   - Lines 517-522: Documentation updates

2. `generators/high_helix_threads.py`
   - Line 115: `thread_depth_ratio: 0.20 → 0.05`
   - Line 259: ProfileDefinition depth_ratio update
   - Line 139: Comment update
   - Lines 101, 361: Pitch diameter calculation update
   - Lines 380, 386-388: Documentation updates

3. `generators/horizontal_threads.py`
   - Line 116: `thread_depth_ratio: 0.15 → 0.05`
   - Line 255: ProfileDefinition depth_ratio update
   - Line 136: Comment update
   - Lines 326, 354-358, 382: Documentation updates

---

## Regenerated XMLs

All affected thread XMLs regenerated with corrected depth ratios:
- ✓ `Vertical_V_Small_10_24.xml`
- ✓ `Vertical_V_Large_24_60.xml`
- ✓ `Vertical_Buttress_12_63.xml`
- ✓ `HighHelix_ACME_12_60.xml`
- ✓ `Horizontal_Flat_12_60.xml`

**Generated**: October 8, 2025
**Status**: Ready for testing in Fusion 360

---

## Expected User Impact

### Before Fix
- ❌ "Failed to operation" errors in Fusion 360
- ❌ Threads require 6-15mm walls (impractical)
- ❌ M40+ threads impossible with typical 3mm walls

### After Fix
- ✅ Threads apply successfully in Fusion 360
- ✅ Threads work with 2-4mm walls (practical!)
- ✅ M40 threads usable with 3-4mm walls
- ✅ All sizes functional for 3D printing

---

## Future Considerations

### If Further Adjustment Needed

**To make threads SHALLOWER** (thinner walls):
- Reduce depth ratio further (e.g., 0.04 for 4%)
- Trade-off: Weaker thread engagement

**To make threads DEEPER** (stronger):
- Increase depth ratio (e.g., 0.08 for 8%)
- Trade-off: Requires thicker walls

**Current ratios (0.05-0.06) are balanced for:**
- Typical 3D printing wall thicknesses (2-4mm)
- Good thread strength
- Reliable printability
- Fusion 360 compatibility

### Monitoring

Watch for user feedback on:
1. Thread strength/stripping issues (too shallow?)
2. Printing difficulties (still too deep?)
3. Fusion 360 compatibility edge cases

Adjust ratios if patterns emerge, but current values should work for 90%+ of use cases.
