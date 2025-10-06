# Installation Guide

## Quick Start

1. **Get the XML files** (choose one):
   - Copy from `examples/` directory (ready to use)
   - Generate custom threads using the generators (see [Customization Guide](../generators/README.md))

2. **Install in Fusion 360** (see platform-specific instructions below)

3. **Restart Fusion 360**

4. **Use the threads**: Create → Thread → Select thread type

---

## Platform-Specific Installation

### Windows

1. Press `Windows + R`
2. Paste: `%localappdata%\Autodesk\webdeploy\Production\`
3. Navigate to: `<latest version>\Fusion\Server\Fusion\Configuration\ThreadData`
4. Copy the XML files here
5. Restart Fusion 360

**Full path example:**
```
C:\Users\YourName\AppData\Local\Autodesk\webdeploy\Production\
  6A0E6A641A6B80F790EC892F553B7624C8BF7C01\Fusion\Server\Fusion\Configuration\ThreadData
```

### macOS

1. Open Finder
2. Press `Cmd + Shift + G`
3. Paste: `~/Library/Application Support/Autodesk/Webdeploy/production/`
4. Right-click `Autodesk Fusion 360.app`
5. Choose "Show Package Contents"
6. Navigate to: `Contents/Libraries/Applications/Fusion/Fusion/Server/Fusion/Configuration/ThreadData`
7. Copy the XML files here
8. Restart Fusion 360

**Full path example:**
```
~/Library/Application Support/Autodesk/Webdeploy/production/
  6A0E6A641A6B80F790EC892F553B7624C8BF7C01/Autodesk Fusion 360.app/
  Contents/Libraries/Applications/Fusion/Fusion/Server/Fusion/Configuration/ThreadData
```

---

## Using Threads in Fusion 360

### Basic Usage

1. Design your part
2. **Create → Thread**
3. Select the cylindrical face where you want threads
4. **Thread Type**: Select from:
   - `3D-Printed V Small (2-12)`
   - `3D-Printed V Large (12-60)`
   - `3D-Printed Buttress 45deg (12-63)`
   - `3D-Print Self-Supporting Small (10-24)`
   - `3D-Print Self-Supporting Medium (24-42)`
   - `3D-Print Self-Supporting Large (42-60)`
5. **Size**: Select nominal diameter
6. **Designation**: Select pitch (e.g., "SSR48x5.0")
7. **Class**: Select tolerance (e.g., "T25")
8. **Thread Length**: Enter length
9. Click **OK**

### For Bottles/Containers (SSR Threads)

**Recommended for 47mm bottle example:**

- **Thread Type**: "3D-Print Self-Supporting Large (42-60)"
- **Size**: "48"
- **Designation**: "SSR48x5.0"
- **Class**: "T25" (standard fit)
- **Length**: 12mm

**Tolerance Selection:**

| Code | Clearance | Use When | Assembly | Seal |
|------|-----------|----------|----------|------|
| **T20** | 0.20mm | Need tight fit | Push & twist | Excellent |
| **T25** | 0.25mm | Standard use | Easy twist | Very Good |
| **T30** | 0.30mm | Loose fit | Very easy | Good (needs O-ring) |

---

## Print Orientation

### For SSR (Self-Supporting) Threads

```
  ╔═══════╗  ← Threads (facing UP)
  ║       ║
  ║       ║  ← Bottle wall
  ║       ║
  ╚═══════╝  ← Bottom (on build plate)
```

**✓ DO:** Print bottom-up (threads facing up)
**✗ DON'T:** Print threads facing down (creates 90° overhangs)

### For Traditional Threads

May require support material depending on orientation. SSR threads are specifically designed to avoid this.

---

## Slicer Settings (Orca Slicer)

### Quick Settings for PETG

**Quality Tab:**
```
Layer height:           0.20mm
First layer height:     0.28mm
Perimeters:            4
Top solid layers:       6
Bottom solid layers:    7
Seam position:         Random
```

**Speed Tab:**
```
External perimeter:     35 mm/s
Internal perimeter:     50 mm/s
First layer:           20 mm/s
```

**Filament Tab (PETG):**
```
Nozzle temp:           230°C
First layer temp:      235-240°C
Bed temp:              75°C
First layer bed:       80°C

Min fan speed:         30%
Max fan speed:         50%
Bridge fan:            100%
```

**Cooling Tab:**
```
Enable fan:            Yes
Slow down if layer <:  15 seconds
```

---

## Testing Protocol

### 1. Print Tolerance Test First

Before printing full parts, create a simple threaded test piece:

1. Design a small threaded plug in Fusion 360
2. Print 3 versions with different tolerances:
   - T20 (tight)
   - T25 (standard)
   - T30 (loose)
3. Test fit each with your mating part
4. Select the best tolerance for your printer/material combination

### 2. Iterative Refinement

| Problem | Solution |
|---------|----------|
| Too loose (>0.5mm gap) | Use tighter tolerance (T25→T20) |
| Too tight (won't thread) | Use looser tolerance (T25→T30) |
| Rough threads | Decrease layer height to 0.15mm |
| Threads drooping | Reduce print temp by 5°C |
| Poor layer adhesion | Increase print temp by 5°C |
| Threads weak | Check extrusion multiplier |

---

## Troubleshooting

### Threads Won't Screw Together

**Causes:**
- Tolerance too tight
- Elephant's foot on first layer
- Print defects or stringing

**Solutions:**
1. Try next looser tolerance class (T20 → T25 → T30)
2. Light sanding with 220-grit sandpaper
3. Adjust "First Layer Compensation" in slicer
4. Improve retraction settings to reduce stringing

### Threads Too Loose / Leaking

**Causes:**
- Tolerance too loose
- Material shrinkage
- Under-extrusion

**Solutions:**
1. Try next tighter tolerance class
2. Add silicone O-ring groove
3. Increase extrusion multiplier by 2-3%
4. Calibrate flow rate

### Poor Thread Surface Quality

**Solutions:**
1. Reduce print speed to 30mm/s for perimeters
2. Decrease layer height to 0.15mm or 0.12mm
3. Increase cooling fan speed
4. Reduce print temperature by 5°C
5. Enable "Seam position: Random"

### Threads Deformed/Droopy

**Solutions:**
1. Reduce print temperature by 5-10°C
2. Increase fan speed to 100%
3. Enable "Slow down for overhangs"
4. Reduce layer height
5. Verify orientation (SSR threads should face UP)

---

## Print Time Estimates

For a 120mm tall × 55mm diameter bottle:

| Quality | Layer Height | Speed | Time | Best For |
|---------|-------------|-------|------|----------|
| Draft | 0.28mm | 60mm/s | ~3h | Testing |
| Standard | 0.20mm | 40mm/s | ~4.5h | Production |
| Fine | 0.15mm | 35mm/s | ~6h | Show pieces |

---

## Important Notes

### Thread Profile Updates

> **Note:** Thread profiles need to be reinstalled after every Fusion 360 update.
>
> Consider using the [ThreadKeeper](https://github.com/thomasa88/ThreadKeeper) plugin to automatically reinstall custom thread profiles after updates.

### Material Recommendations

**Tested materials:**
- **PETG** (recommended): 230-240°C, 30-50% fan
- **PLA**: 205-215°C, 50-100% fan, tighter tolerances may be needed
- **ABS**: 240-250°C, minimal fan, looser tolerances recommended

---

## Success Metrics

Your threads are working well when:

- ✓ Threads engage smoothly without forcing
- ✓ 1-2 full rotations to fully engage
- ✓ Slight resistance but not binding
- ✓ Water-tight seal (test with water if needed)
- ✓ No visible defects on thread surfaces
- ✓ Consistent across multiple prints

---

## Next Steps

1. **Install XML files** in Fusion 360 ThreadData folder
2. **Print tolerance test** (T20, T25, T30)
3. **Select best tolerance** for your setup
4. **Print your parts!**

For detailed thread information:
- [SSR Threads Documentation](SSR_THREADS.md)
- [Traditional Threads Documentation](TRADITIONAL_THREADS.md)
- [Customization Guide](../generators/README.md)
