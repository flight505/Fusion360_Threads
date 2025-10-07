# Fusion 360 3D-Printable Thread Profiles

Custom thread profiles optimized for FDM 3D printing, designed to work reliably with consumer 3D printers.

## 🎯 Three Thread Systems

### ⬆️ Vertical-Optimized Threads ⭐ **EASIEST TO PRINT**

**Pre-scaled threads for effortless vertical printing** - Just print at 100%, no scaling needed!

- **1.5× pitch spacing** - 50% more support material between threads
- **Gentler angles** - Significantly easier overhangs
- **V-threads** (10-60mm) - General purpose, optimized pitch
- **Buttress threads** (12-63mm) - Jar/container lids, one-way load bearing

**Best for:** Vertical printing, bottles/jars, print-in-place, prototyping, reliable prints every time

**Why use these?** No slicer scaling, no guesswork - these threads are already optimized for vertical printing with maximum "meat" underneath each layer.

[📁 Get XML files](examples/vertical/)

### 🔩 [Traditional 3D-Printable Threads](docs/TRADITIONAL_THREADS.md)

General-purpose threads with print-friendly pitches:
- **V-threads** (2-60mm) - 60° profile, standard metric sizing
- **Buttress threads** (12-63mm) - 45° profile, optimized for jars/containers
- **Triple-start threads** (12-60mm) - 3× faster travel, quick-action closures
- **Trapezoid threads** (10-60mm) - 25° minimal overhang angle

**Best for:** Standard applications, when you want traditional metric sizing, compatibility with metal threads

[📖 Read full documentation](docs/TRADITIONAL_THREADS.md) | [📁 Get XML files](examples/traditional/) | [⚡ Multi-start](examples/multi-start/) | [📐 Trapezoid](examples/trapezoid/)

### 🍾 [SSR: Self-Supporting Rounded Threads](docs/SSR_THREADS.md)

Innovative thread system that prints **without support material**:
- **30° flank angles** - Creates ~35° overhangs (well under 45° FDM limit)
- **Rounded profile** - Eliminates sharp corners for smooth printing
- **Bottom-up printing** - Print with threads facing up, no supports needed
- **Three size ranges** - Small (10-24mm), Medium (24-42mm), Large (42-60mm)

**Best for:** Water-tight seals, smooth operation, support-free printing, specific SSR tolerance system

[📖 Read full documentation](docs/SSR_THREADS.md) | [📁 Get XML files](examples/ssr/)

---

## 🚀 Quick Start

### Option 1: Use Pre-Generated Profiles

**Fastest way to get started:**

1. **Download XML files** from [`examples/`](examples/) directory:
   - [`examples/vertical/`](examples/vertical/) - ⭐ **Vertical-Optimized** (easiest to print!)
   - [`examples/traditional/`](examples/traditional/) - V-threads and Buttress
   - [`examples/ssr/`](examples/ssr/) - Self-Supporting Rounded threads
   - [`examples/multi-start/`](examples/multi-start/) - Triple-start threads
   - [`examples/trapezoid/`](examples/trapezoid/) - Trapezoid threads

2. **Install in Fusion 360:**
   - **Windows:** `%localappdata%\Autodesk\webdeploy\Production\<version>\Fusion\Server\Fusion\Configuration\ThreadData`
   - **macOS:** `~/Library/Application Support/Autodesk/Webdeploy/production/<version>/...ThreadData`

3. **Restart Fusion 360**

4. **Use:** Create → Thread → Select your thread type

[📖 Detailed installation instructions](docs/INSTALLATION.md)

### Option 2: Generate Custom Threads

**For customization:**

```bash
# Clone repository
git clone https://github.com/flight505/Fusion360_Threads.git
cd Fusion360_Threads

# Generate Vertical-Optimized threads (recommended!)
python generators/vertical_threads.py

# Generate traditional threads
python generators/traditional_threads.py

# Generate SSR threads
python generators/ssr_threads.py

# Generate triple-start threads
python generators/triple_start_threads.py

# XMLs appear in output/ directory
```

Customize sizes, pitches, and tolerances by editing the generator scripts.

[📖 Customization guide](generators/README.md)

---

## 🎨 Pro Tip: Z-Scaling for Easier Printing

**Make any thread easier to print by vertically stretching it!**

When you scale a threaded part on the Z-axis only (e.g., 125% or 150%), the threads become **wider and gentler**, making them much easier to print:

### Quick Guide

**In Your Slicer (Easiest):**
```
1. Import threaded STL
2. Scale: X=100%, Y=100%, Z=125%
3. Slice and print!
```

**Recommended Z-Scale Factors:**
- **V-threads / Buttress**: 1.25× to 1.5× (125-150%)
- **Triple-start threads**: 1.5× to 2.0× (150-200%)
- **SSR threads**: Already optimized, no scaling needed
- **Trapezoid threads**: Already optimized, 1.0-1.25× if desired

### Why It Works

Z-scaling increases the pitch (vertical spacing between threads) while keeping the diameter the same. This:
- ✅ Gives each thread layer more support material underneath
- ✅ Makes the thread flanks more gradual (gentler angles)
- ✅ Reduces overhang difficulty significantly
- ✅ Still mates with standard threads (just coarser engagement)

**Perfect for:** Print-in-place designs, prototyping, difficult-to-print threads

[📖 Full Z-scaling guide and math](docs/THREAD_ANGLES_EXPLAINED.md#-advanced-technique-z-scaling-for-easier-printing)

---

## 📂 Repository Structure

```
fusion360-threads/
├── examples/              # Ready-to-use XML files
│   ├── vertical/         # ⭐ Vertical-Optimized threads (3 files) - EASIEST
│   ├── traditional/      # V-threads and Buttress (3 files)
│   ├── ssr/              # Self-Supporting Rounded (3 files)
│   ├── multi-start/      # Triple-start threads (1 file)
│   └── trapezoid/        # Trapezoid threads (1 file)
├── generators/           # Python scripts to generate custom threads
│   ├── vertical_threads.py      # ⭐ Vertical-Optimized generator
│   ├── traditional_threads.py
│   ├── ssr_threads.py
│   ├── triple_start_threads.py
│   ├── trapezoid_threads.py
│   └── README.md                # Customization guide
├── docs/                # Detailed documentation
│   ├── SSR_THREADS.md          # SSR thread system guide
│   ├── TRADITIONAL_THREADS.md   # Traditional thread guide
│   ├── THREAD_ANGLES_EXPLAINED.md  # Angle analysis & Z-scaling
│   ├── INSTALLATION.md          # Installation instructions
│   └── research/                # Deep research documents
└── output/              # Your custom generated XMLs go here
```

---

## 🎓 Why These Thread Profiles?

Standard thread profiles (metric, UTS, etc.) are designed for metal machining and don't work well for FDM 3D printing:

| Issue | Standard Threads | Our Profiles |
|-------|-----------------|--------------|
| **Pitch too fine** | 0.5-1.5mm typical | 1.25-6.0mm print-friendly |
| **Sharp corners** | Square/sharp profile | Rounded for layer adhesion |
| **Steep overhangs** | 60°+ angles | ≤35° for SSR threads |
| **Needs supports** | Yes for bottles | No (SSR only) |
| **Tight tolerances** | ±0.1mm or less | Clearance classes for printing |

---

## 🔧 Thread Comparison

### When to Use Traditional Threads

✅ General purpose threading
✅ Standard metric sizing needed
✅ Support material is okay
✅ Sizes 2-60mm
✅ Compatible with existing designs

### When to Use SSR Threads

✅ **Bottles and containers**
✅ **No support material available**
✅ Water-tight seals needed
✅ Bottom-up print orientation
✅ Sizes 10-60mm
✅ Faster printing (no support removal)

---

## 📋 Available Thread Profiles

### Traditional Profiles

| Profile | Size Range | Pitch Range | Classes | File |
|---------|-----------|-------------|---------|------|
| V Small | 2-12mm | 0.40-1.75mm | C10-C30 | [V_Small_2_12.xml](examples/traditional/V_Small_2_12.xml) |
| V Large | 12-60mm | 1.75-6.00mm | C20-C50 | [V_Large_12_60.xml](examples/traditional/V_Large_12_60.xml) |
| Buttress 45° | 12-63mm | 3.0-5.0mm | C15-C40 | [Buttress_12_63.xml](examples/traditional/Buttress_12_63.xml) |
| **Triple-Start** ⚡ | **12-60mm** | **4.5-18.0mm lead** | **C15-C40** | **[Triple_Start_12_60.xml](examples/multi-start/Triple_Start_12_60.xml)** |

### SSR Profiles ⭐

| Profile | Size Range | Pitch Range | Classes | File |
|---------|-----------|-------------|---------|------|
| SSR Small | 10-24mm | 1.25-3.00mm | T10-T35 | [SSR_Small_10_24.xml](examples/ssr/SSR_Small_10_24.xml) |
| SSR Medium | 24-42mm | 3.00-4.50mm | T15-T40 | [SSR_Medium_24_42.xml](examples/ssr/SSR_Medium_24_42.xml) |
| SSR Large | 42-60mm | 4.50-6.00mm | T20-T50 | [SSR_Large_42_60.xml](examples/ssr/SSR_Large_42_60.xml) |

**Tolerance Classes:**
- **Traditional (C-classes):** Radial clearance in 0.01mm (C20 = 0.20mm clearance)
- **SSR (T-classes):** Radial clearance in 0.01mm (T25 = 0.25mm clearance)

---

## 🖨️ Print Orientation Guide

### Traditional Threads
May require supports depending on geometry. Orient to minimize overhangs.

### SSR Threads (Self-Supporting)
```
  ╔═══════╗  ← Threads facing UP ✓
  ║       ║
  ║       ║  ← Bottle wall
  ║       ║
  ╚═══════╝  ← Bottom on build plate
```

**✓ DO:** Print bottom-up (threads facing up)
**✗ DON'T:** Print threads facing down

---

## 🛠️ Typical Use Cases

### Water Bottles / Storage Containers
**Use:** [SSR Large](examples/ssr/SSR_Large_42_60.xml)
**Example:** 48mm diameter, 5.0mm pitch, T25 tolerance
**Print:** Bottom-up, no supports

### Jar Lids / Canning
**Use:** [Buttress 45°](examples/traditional/Buttress_12_63.xml)
**Example:** 48mm diameter, 4.0mm pitch, C20 tolerance
**Print:** With supports if needed

### Small Caps / Vials
**Use:** [SSR Small](examples/ssr/SSR_Small_10_24.xml) or [V Small](examples/traditional/V_Small_2_12.xml)
**Example:** 12mm diameter, 1.75mm pitch, T20/C20 tolerance

### General Purpose
**Use:** [V Large](examples/traditional/V_Large_12_60.xml)
**Example:** Standard metric-style threads, wider pitches

### Quick-Action Closures / Lead Screws ⚡
**Use:** [Triple-Start](examples/multi-start/Triple_Start_12_60.xml)
**Example:** M30 × Ph9.0P3.0 (3-start) - Opens/closes in 1-2 turns
**Print:** Vertically oriented, C20-C25 tolerance, 0.12-0.15mm layers

---

## 🧪 Tested With

- **Printers:** FLSUN S1 Pro (Delta), Standard Cartesian FDM printers
- **Materials:** PETG (Azurefilm HS), PLA, ABS
- **Slicers:** Orca Slicer 2.3.1, PrusaSlicer, Cura
- **Nozzles:** 0.4mm standard, CM2™ 0.4mm
- **Layer Heights:** 0.12mm - 0.30mm

Works with most FDM printers and materials. See [Installation Guide](docs/INSTALLATION.md) for slicer settings.

---

## ⚠️ Important Limitations

### Fusion 360 Thread Visualization

**What you see in Fusion 360 vs. what you get when printing:**

| Aspect | Fusion 360 Display | Actual 3D Print |
|--------|-------------------|-----------------|
| **Thread profile** | Simplified/sharp V-shape | Naturally rounded by FDM process |
| **Crest/root shape** | Square or sharp corners | Rounded due to nozzle diameter |
| **Surface quality** | Clean CAD geometry | Layer lines, slight roughness |

**Why this happens:**
- Fusion 360's custom thread XML format only controls diameters (major, pitch, minor)
- Thread profile shape, rounding radii, and precise cross-sections cannot be specified
- The visual representation is a simplified approximation

**Good news:**
- ✓ Diameters and clearances are correct
- ✓ FDM printing naturally rounds sharp corners (0.4mm nozzle + material flow)
- ✓ Threads print and function as designed
- ✓ The "rounded" profiles work due to the printing process, not CAD geometry

### Multi-Start Thread Behavior

**Triple-start threads are continuous spirals:**
- 3 parallel helical threads starting 120° apart
- No stopping or starting points - continuous from start to end
- This is **correct behavior**, not a limitation
- Different from interrupted threads (which cannot be created via XML)

See [Troubleshooting Guide](docs/INSTALLATION.md#troubleshooting) for common issues.

---

## 📚 Documentation

- **[Installation Guide](docs/INSTALLATION.md)** - Platform-specific installation, slicer settings, troubleshooting
- **[SSR Threads Guide](docs/SSR_THREADS.md)** - Complete guide to self-supporting threads
- **[Traditional Threads Guide](docs/TRADITIONAL_THREADS.md)** - V-thread and Buttress documentation
- **[Customization Guide](generators/README.md)** - How to modify and generate custom thread profiles

---

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report issues or bugs
- Suggest new thread profiles or size ranges
- Share your print results and settings
- Submit pull requests with improvements

---

## 📄 License

MIT License - Free for personal and commercial use

---

## 🙏 Credits

- **Based on:** Fusion 360 custom thread XML format
- **Inspiration:** Trapezoidal thread generator by thomas.landahl
- **3D Printing Research:** Hydra Research design rules, FDM overhang guidelines
- **Tested by:** Community contributors

---

## ⚡ Quick Links

- [Get Started →](docs/INSTALLATION.md)
- [Examples →](examples/)
- [Generate Custom →](generators/README.md)
- [SSR Threads →](docs/SSR_THREADS.md)
- [Traditional Threads →](docs/TRADITIONAL_THREADS.md)

---

**Version:** 1.0
**Updated:** January 2025
**Status:** Production Ready
