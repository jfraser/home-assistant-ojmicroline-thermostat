# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.0] - 2026-02-14

### Added

- **Schedule Management Services**
  - New service `ojmicroline_thermostat.get_schedule` to retrieve current thermostat schedule
  - New service `ojmicroline_thermostat.update_schedule` to modify thermostat schedule
  - Services fire events for integration with automations
  - Full support for OJ Microline schedule format (Days, Events, Clock, Temperature)

- **Enhanced Energy Monitoring**
  - New sensor: `Energy Today` - Today's energy consumption
  - New sensor: `Energy Yesterday` - Yesterday's energy consumption
  - New sensor: `Energy Last 7 Days` - Total consumption over last 7 days
  - Renamed existing sensor to `Energy Usage Total` for clarity
  - All energy sensors compatible with Home Assistant Energy Dashboard

- **Documentation**
  - Comprehensive README with feature documentation
  - Service usage examples with YAML configurations
  - Lovelace card examples
  - Automation examples for schedule management
  - New DEVELOPER_GUIDE.md for contributors
  - Energy Dashboard integration instructions

### Changed

- Improved sensor naming for better clarity
- Enhanced service error handling and logging
- Updated manifest version to 1.4.0

### Technical Details

- Services registered in `__init__.py` with proper error handling
- Service definitions in `services.yaml` with examples
- New energy sensors use appropriate state classes for statistics
- Schedule updates trigger coordinator refresh for immediate UI updates

## [1.3.0] - Previous Release

### Features from Previous Versions

- Climate entity with temperature control
- Multiple preset modes (Schedule, Comfort, Manual, Vacation, Frost Protection, Boost, Eco)
- Temperature sensors (Room, Floor, Set Point, Min/Max)
- Binary sensors (Online, Heating, Adaptive Mode, Window Detection)
- Basic energy monitoring
- HACS support
- UI-based configuration flow
- Support for WD5 and WG4 series thermostats

[1.4.0]: https://github.com/robbinjanssen/home-assistant-ojmicroline-thermostat/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/robbinjanssen/home-assistant-ojmicroline-thermostat/releases/tag/v1.3.0
