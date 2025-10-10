# Changelog - Triple-Start Thread Generator Add-In

All notable changes to this project will be documented in this file.

## [1.0.1] - 2025-01-XX (In Progress)

### Added
- **Core thread generation implementation** (`lib/thread_generator.py`)
  - `create_thread_segment()` - Creates single 60° helical thread segment
  - `generate_male_thread()` - Complete external thread generation
  - `generate_female_thread()` - Complete internal thread generation
  - `add_alignment_stops()` - Alignment stop feature creation (framework)

### Changed
- Updated `CreateThreadCommand.py` to call actual generation functions
- Integrated thread generation into command execute handler
- Added detailed success messages with thread parameters
- Bumped version to 1.0.1

### Technical Details
- Uses Fusion 360 Coil feature to create helical paths
- Sweeps thread profile along helical path
- Creates 3 segments at 0°, 120°, 240° angular positions
- Applies external/internal tolerances automatically

### Status
- ✅ Helical path generation (using Coil feature)
- ✅ Profile sweep along path
- ✅ Basic thread segment creation
- ⚠️ Segment trimming (pending - currently creates full helix)
- ⚠️ Chamfer application (framework exists)
- ⚠️ Alignment stops (framework exists)
- ⚠️ Physical testing (pending)

### Known Limitations
- Segments are full helixes (not trimmed to 60° arcs yet)
- Chamfers not applied (placeholder implementation)
- Alignment stops not created (placeholder implementation)
- No interference checking between male/female
- Performance not optimized

## [1.0.0] - 2025-01-XX

### Added
- Initial release with Phase 1-3 complete
- Complete UI with all parameters
- Face selection and validation
- Thread geometry calculations
- Thread profile system (V-thread, Buttress, Rounded, Custom)
- Parameter auto-suggestion
- Comprehensive documentation
- User guide with 500+ lines
- Installation instructions

### Features
- Face-based selection (male/female)
- Multiple thread profiles
- Tolerance presets (C15-C40) with custom option
- Segment arc configuration (30-90°)
- Chamfer options
- Alignment stop options
- Real-time parameter validation
- Automatic diameter-based suggestions

### Documentation
- Add-in README with quick start
- Comprehensive user guide
- API documentation in code
- Development status tracking
- Installation guide for Windows/macOS

---

## Version History

### Version Numbering
- **1.0.x** - Core functionality releases
- **1.1.x** - Advanced features and optimizations
- **2.0.x** - Multi-start variants (2-start, 4-start, 5-start)

### Roadmap

**Version 1.1.0** (Next major release)
- Complete segment trimming to actual 60° arcs
- Functional chamfer application
- Alignment stop geometry creation
- Preview mode with transparency
- Progress indicators
- Physical test validation

**Version 1.2.0**
- Performance optimizations
- Batch generation (multiple thread pairs)
- Preset library management
- Configuration save/load
- Improved error recovery

**Version 2.0.0**
- Support for 2-start, 4-start, 5-start threads
- Custom thread profile editor
- Thread strength calculator
- Assembly-level validation
- G-code optimization suggestions

---

## Migration Guide

### From 1.0.0 to 1.0.1

**No breaking changes** - Add-in is backward compatible

**New Features Available:**
- Actual thread generation (experimental)
- Male and female threads created simultaneously
- Detailed generation feedback

**Note:** This is an alpha release. Generated threads may not be print-ready:
- Segments are continuous helixes (not segmented yet)
- Chamfers and stops are not applied
- Manual cleanup may be required

**Recommendation:** 
- Use for testing geometry calculations
- Verify thread dimensions before printing
- Manual segment trimming may be needed in Fusion 360

---

## Contributors

**Phase 1-3 (v1.0.0):**
- Core architecture and UI
- Mathematical models
- Documentation

**Phase 4 (v1.0.1):**
- Thread generation implementation
- Fusion 360 API integration
- Helical path creation

---

## Support

- **Issues:** Report bugs on GitHub Issues
- **Documentation:** See `/docs/TRIPLE_START_ADDIN_GUIDE.md`
- **Community:** Fusion 360 API Forum

---

**License:** MIT  
**Project:** Fusion360_Threads  
**Status:** Alpha (Active Development)

