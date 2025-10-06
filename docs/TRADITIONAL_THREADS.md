# Fusion 360 Thread Profiles for 3D-Printed Threads

Fusion 360 comes with various thread standards, most of which are not a great fit for 3D printing because they are too fine to work well when printed.
This project defines thread profiles that are aimed at 3D printing so that they work, even when printed with lower detail settings (e.g. 0.30mm layer height).

## What's in the Box?

- `V_Small_2_12.xml` – 60 degree V-threads sized 2-12mm with print-friendly pitches (0.40-1.75mm). Includes clearance classes C10, C15, C20, C25, C30 (radial offsets 0.10-0.30mm).
- `V_Large_12_60.xml` – 60 degree V-threads sized 12-60mm with coarse pitches (1.75-6.00mm). Includes classes C20, C25, C30, C40, C50 (offsets 0.20-0.50mm).
- `Buttress_12_63.xml` – 45 degree buttress threads sized 12-63mm. Pitches follow common lid standards (3.0mm, 4.0mm, 4.233mm, 5.0mm) with classes C15, C20, C25, C30, C40.

Clearance classes express radial clearance in millimetres: the offset is subtracted from the male diameters and added to the female diameters so mated parts gain twice the listed value in total diametral clearance.

## Install and Use

If you just want to use the profiles with no customization, copy any of the generated XML files (`V_Small_2_12.xml`, `V_Large_12_60.xml`, `Buttress_12_63.xml`) into the following directory and then restart Fusion 360.

**On Windows:**
```
%localappdata%\Autodesk\webdeploy\Production\<version ID>\Fusion\Server\Fusion\Configuration\ThreadData
```

**On Mac OS:**

*Macintosh HD> Users> [Username] > Library > Application Support > Autodesk > Webdeploy > production > [Version specific ID] > Then right click on "Autodesk Fusion 360" and choose Show Package Contents > Contents > Libraries > Applications > Fusion > Fusion > Server > Fusion > Configuration >ThreadData*

(see also [here](https://knowledge.autodesk.com/support/fusion-360/learn-explore/caas/sfdcarticles/sfdcarticles/Custom-Threads-in-Fusion-360.html))

When you now create or edit a *Thread* feature, you should be able to select the Thread Type *"3D-Printed V Small (2-12)"*, *"3D-Printed V Large (12-60)"*, or *"3D-Printed Buttress 45deg (12-63)"*.

![Select Thread Type in Fusion 360](ss_fusion.png)

> Note: Profiles will need to be reinstalled after every Fusion 360 update. To do this automatically, check out the [ThreadKeeper](https://github.com/thomasa88/ThreadKeeper) plugin.

## Generating Customized Profiles

You can regenerate the XML files using the `main.py` script. Python 3.9 or newer is required.

```bash
python main.py
```

Running the script overwrites `V_Small_2_12.xml`, `V_Large_12_60.xml`, and `Buttress_12_63.xml` in the working directory.

Customization is controlled by the configuration blocks near the top of `main.py`:

- `SMALL_METRIC_MAP` and `LARGE_METRIC_MAP` define the nominal size to pitch mapping for the two V-thread sets.
- `Metric3DPrintedBySize` consumes those maps along with the class offset list (in millimetres).
- `BUTTRESS_MAP` drives the buttress family; duplicate sizes can carry multiple pitches (e.g. 48mm has 4.0mm and 4.233mm entries).
- `BottleButtress` accepts crest/root fractions and a height fraction (0.27 × pitch) to match the jar/lid profile supplied in the printable dataset.

If you need different flank angles or alternate clearances, adjust the relevant dictionaries or class constructor parameters and regenerate the XML.
