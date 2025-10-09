# Fusion 360 Add-Ins

This directory contains Fusion 360 add-ins that complement the XML thread generators, providing more advanced functionality through direct API integration.

## Available Add-Ins

### Triple-Start Thread Generator

**Status:** Alpha (Phase 1-3 Complete, UI Functional, Geometry Generation In Progress)  
**Location:** `TripleStartThreads/`  
**Purpose:** Automate creation of segmented triple-start threads optimized for 3D printing

**Key Features:**
- Face-based selection for male/female thread pairs
- Multiple thread profiles (V-thread, Buttress, Rounded)
- Automatic parameter suggestion and validation
- Segmented thread geometry (60° segments with gaps)
- Lead-in chamfers for easy engagement
- Alignment stops for tactile "click"

**Current Capabilities:**
- ✅ Complete UI with all parameters
- ✅ Face selection and analysis
- ✅ Parameter calculation and validation
- ✅ Error handling and user feedback
- ⚠️ Thread generation pending implementation

**Documentation:**
- [Add-In README](TripleStartThreads/README.md) - Installation and quick start
- [User Guide](../docs/TRIPLE_START_ADDIN_GUIDE.md) - Comprehensive reference
- [Status Document](STATUS.md) - Development progress and roadmap

**Installation:**
See [TripleStartThreads/README.md](TripleStartThreads/README.md) for detailed installation instructions.

Quick install:
1. Open Fusion 360
2. Go to UTILITIES → ADD-INS → Scripts and Add-Ins
3. Click Add-Ins tab → green + button
4. Navigate to `TripleStartThreads` folder
5. Click Run

---

## Add-In vs XML Generators

### When to Use XML Generators

Use the XML thread generators (`/generators/` directory) when:
- ✓ You want continuous threads (not segmented)
- ✓ You're comfortable with Fusion 360's built-in Thread command
- ✓ You need simple, fast thread application
- ✓ Standard profiles are sufficient (V-thread, Buttress, SSR)
- ✓ You want XML files you can share and reuse

**Advantages:**
- Very fast thread application (seconds)
- No scripting or API interaction
- XML files are portable and shareable
- Works with any Fusion 360 version that supports custom threads

**Limitations:**
- Limited to continuous helical threads
- Cannot create segmented threads
- No automatic male/female pairing
- Manual chamfer and alignment feature creation

### When to Use Add-Ins

Use the Triple-Start Thread add-in when:
- ✓ You need segmented threads (better for 3D printing)
- ✓ You want automated male/female pair generation
- ✓ You need alignment features and chamfers automatically
- ✓ You prefer face-based selection workflow
- ✓ You want parameter validation and suggestions

**Advantages:**
- Full control over geometry
- Can create segmented threads
- Automatic pairing of male/female
- Built-in validation and error prevention
- Integrated chamfers and alignment stops

**Limitations:**
- More complex installation
- Requires Python/API knowledge for modifications
- Performance depends on geometry complexity
- Fusion 360 version compatibility considerations

---

## Development

### Prerequisites for Add-In Development

- Fusion 360 (2022 or later)
- Python 3.x (included with Fusion 360)
- Text editor or IDE
- Understanding of Fusion 360 API
- Git for version control

### Project Structure

```
fusion360_addins/
├── README.md                          # This file
├── STATUS.md                          # Development status and roadmap
└── TripleStartThreads/                # Triple-start thread add-in
    ├── TripleStartThreads.py          # Main entry point
    ├── TripleStartThreads.manifest    # Add-in metadata
    ├── README.md                      # Add-in documentation
    ├── commands/                      # Command handlers
    │   ├── __init__.py
    │   └── CreateThreadCommand.py     # Thread creation command
    ├── lib/                           # Core libraries
    │   ├── __init__.py
    │   ├── thread_geometry.py         # Geometry calculations
    │   ├── thread_profiles.py         # Profile definitions
    │   └── fusion_helpers.py          # Fusion 360 API helpers
    └── resources/                     # Icons and assets
        └── 16x16.png                  # Command icon
```

### Adding New Add-Ins

To create a new add-in in this directory:

1. **Create Directory Structure**
   ```
   NewAddin/
   ├── NewAddin.py
   ├── NewAddin.manifest
   ├── README.md
   ├── commands/
   ├── lib/
   └── resources/
   ```

2. **Follow Fusion 360 Add-In Guidelines**
   - See [Fusion 360 API Documentation](https://help.autodesk.com/view/fusion360/ENU/?guid=GUID-A92A4B10-3781-4925-94C6-47DA85A4F65A)
   - Use command pattern for UI interactions
   - Implement proper error handling
   - Provide user feedback

3. **Update This README**
   - Add new add-in to "Available Add-Ins" section
   - Document purpose and status
   - Link to add-in's README

### Contributing

Contributions to add-in development are welcome!

**Ways to Contribute:**
- Complete pending implementations
- Add new features
- Improve documentation
- Report bugs and issues
- Share test results and feedback
- Create video tutorials

**Development Workflow:**
1. Fork repository
2. Create feature branch
3. Develop and test in Fusion 360
4. Update documentation
5. Submit pull request

**Testing Requirements:**
- All new code must be tested in Fusion 360
- Physical 3D print tests for geometry features
- Documentation updated
- No breaking changes without discussion

---

## Resources

### Fusion 360 API

- [Official API Documentation](https://help.autodesk.com/view/fusion360/ENU/?guid=GUID-A92A4B10-3781-4925-94C6-47DA85A4F65A)
- [API Samples on GitHub](https://github.com/AutodeskFusion360/Fusion360_API_Python_Samples)
- [Community Forum](https://forums.autodesk.com/t5/fusion-360-api-and-scripts/bd-p/22)

### Learning Resources

- [Fusion 360 API First Script Tutorial](https://help.autodesk.com/view/fusion360/ENU/?guid=GUID-62045F05-80A7-449F-9FB1-5D9A2C4A1C55)
- [Command Pattern Guide](https://help.autodesk.com/view/fusion360/ENU/?guid=GUID-C1BF7FBF-6D35-4490-984B-11EB26232EAD)
- [API Object Model](https://help.autodesk.com/view/fusion360/ENU/?guid=GUID-7B5A90C8-E94C-48DA-B16B-430729B734DC)

### Related Projects

- [Fusion360_Threads XML Generators](../generators/) - Companion XML generator scripts
- [CustomThreads by BalzGuenat](https://github.com/BalzGuenat/CustomThreads) - Inspiration for XML approach
- [Fusion 360 Gallery](https://github.com/topics/fusion360) - Community projects

---

## FAQ

**Q: Do I need programming knowledge to use these add-ins?**
A: No for using, yes for modifying. Installation and usage require only basic Fusion 360 knowledge. Customization requires Python and API familiarity.

**Q: Will these work with Fusion 360 Personal/Student versions?**
A: Yes, add-ins work with all Fusion 360 versions that support the API.

**Q: Can I use these add-ins commercially?**
A: Yes, MIT license allows commercial use. Check your Fusion 360 license for CAD software restrictions.

**Q: How do I report bugs?**
A: Use GitHub Issues in the main repository. Include:
- Fusion 360 version
- Operating system
- Steps to reproduce
- Error messages
- Screenshots if applicable

**Q: Can I create custom thread profiles?**
A: Yes! Edit `lib/thread_profiles.py` to add new profile classes. See code comments for guidance.

**Q: Why isn't my add-in loading?**
A: Check:
1. Folder structure matches documentation
2. Python path includes lib directory
3. Fusion 360 Scripts/Add-Ins dialog shows any error messages
4. Manifest file is valid JSON
5. You clicked "Run" in the add-ins list

**Q: How do I update to a new version?**
A: 
1. Stop the add-in in Scripts/Add-Ins dialog
2. Replace the entire add-in folder with new version
3. Restart Fusion 360 (or reload add-in)

---

## Support

- **Documentation**: See individual add-in README files and user guides
- **Issues**: GitHub Issues for bug reports
- **Discussions**: GitHub Discussions for questions
- **Community**: Autodesk Fusion 360 API Forum

---

## License

MIT License - See [LICENSE](../LICENSE) file in repository root

Free for personal and commercial use. Attribution appreciated but not required.

---

**Last Updated:** January 2025  
**Repository:** [Fusion360_Threads](https://github.com/flight505/Fusion360_Threads)  
**Status:** Active Development

