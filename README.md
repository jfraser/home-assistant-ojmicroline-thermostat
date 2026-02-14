<!-- PROJECT SHIELDS -->
[![hacs_badge][hacs-shield]][hacs-url]
![Project Stage][project-stage-shield]

![Project Maintenance][maintenance-shield]
[![Maintainability][maintainability-shield]][maintainability-url]

# OJ Microline Thermostat Integration for Home Assistant

The OJ Microline Thermostat integration allows you to control your
thermostat from Home Assistant.

It has been tested and developed on the following models:

## Supported models

| Model            |
|------------------|
| OWD5             |
| UWG4             |
| WCD5             |

After installation you can add the thermostat through the integration page. The integration supports:

- Setting preset modes and temperature
- Adjusting HVAC mode (will reset it to the schedule preset)
- Schedule management via services
- Enhanced energy monitoring with historical data

## Requirements

Your thermostat needs to be connected to the internet. For OWD5 model thermostats you will need the API key and customer ID that is used by the app that you currently use to control your thermostat.

## HACS installation

Add this integration using HACS by searching for `OJ Microline Thermostat` on the `Integrations` page.

## Manual installation

Create a directory called `ojmicroline_thermostat` in the `<config directory>/custom_components/` directory on your Home Assistant instance.
Install this integration by copying all files in `/custom_components/ojmicroline_thermostat/` folder from this repo into the new `<config directory>/custom_components/ojmicroline_thermostat/` directory you just created.

## Configuration

[![ha_badge][ha-add-shield]][ha-add-url]

To configure the integration, add it using [Home Assistant integrations][ha-add-url]. This will provide you with a configuration screen where you enter the customer ID, API key, username and password.

## Features

### Climate Control

The integration provides a climate entity for each thermostat with the following features:

- Temperature control (manual and preset-based)
- Multiple preset modes:
  - Schedule - Follow the programmed schedule
  - Comfort - Temporary comfort temperature
  - Manual - Manual temperature control
  - Vacation - Vacation mode with set temperature
  - Frost Protection - Prevent freezing
  - Boost - Maximum heating
  - Eco - Energy-saving mode

### Sensors

The integration creates multiple sensors for each thermostat:

**Temperature Sensors:**
- Room Temperature
- Floor Temperature
- Temperature Set Point
- Temperature Range (Min/Max)

**Energy Sensors:**
- Energy Usage Total - Total cumulative energy consumption
- Energy Today - Energy consumed today
- Energy Yesterday - Energy consumed yesterday
- Energy Last 7 Days - Total energy consumed in the last 7 days

**Status Sensors:**
- Sensor Mode (Floor/Room/Room+Floor)
- Boost End Time
- Comfort End Time
- Vacation Begin/End Time

**Binary Sensors:**
- Online Status
- Heating Status
- Adaptive Mode
- Window Detection

### Schedule Management

The integration provides services to manage thermostat schedules:

#### Get Schedule

Retrieve the current schedule from a thermostat:

```yaml
service: ojmicroline_thermostat.get_schedule
target:
  entity_id: climate.bedroom_thermostat
```

This service fires an event `ojmicroline_thermostat_schedule_retrieved` with the schedule data that you can listen to in automations.

#### Update Schedule

Update the thermostat schedule:

```yaml
service: ojmicroline_thermostat.update_schedule
target:
  entity_id: climate.bedroom_thermostat
data:
  schedule_data:
    Days:
      - WeekDayGrpNo: 1  # Monday (0=Sunday, 1=Monday, etc.)
        Events:
          - Clock: "06:00:00"
            Temperature: 2100  # Temperature in centidegrees (21.00°C)
            Active: true
          - Clock: "08:00:00"
            Temperature: 1800  # 18.00°C
            Active: true
          - Clock: "17:00:00"
            Temperature: 2100  # 21.00°C
            Active: true
          - Clock: "23:00:00"
            Temperature: 1800  # 18.00°C
            Active: true
      - WeekDayGrpNo: 2  # Tuesday
        Events:
          - Clock: "06:00:00"
            Temperature: 2100
            Active: true
          # Add more events...
      # Add more days...
```

**Important Notes:**
- Temperature values are in centidegrees (multiply Celsius by 100)
- WeekDayGrpNo: 0=Sunday, 1=Monday, 2=Tuesday, etc.
- Each day should have at least one event
- Clock format is "HH:MM:SS"

### Energy Dashboard Integration

The energy sensors are compatible with Home Assistant's Energy Dashboard. The following sensors can be used:

- **Energy Usage Total**: Use this for tracking total consumption over time
- **Energy Today**: Daily consumption tracking
- **Energy Last 7 Days**: Weekly consumption trends

To add to your Energy Dashboard:
1. Go to Settings → Dashboards → Energy
2. Add an "Individual Device" consumption
3. Select the "Energy Usage Total" sensor from your thermostat

### Lovelace Card Example

Here's an example Lovelace card configuration:

```yaml
type: vertical-stack
cards:
  - type: thermostat
    entity: climate.bedroom_thermostat
    name: Bedroom Thermostat

  - type: entities
    title: Temperature Sensors
    entities:
      - entity: sensor.bedroom_thermostat_temperature_room
        name: Room Temperature
      - entity: sensor.bedroom_thermostat_temperature_floor
        name: Floor Temperature
      - entity: sensor.bedroom_thermostat_temperature_set_point
        name: Target Temperature

  - type: entities
    title: Energy Usage
    entities:
      - entity: sensor.bedroom_thermostat_energy_today
        name: Today
      - entity: sensor.bedroom_thermostat_energy_yesterday
        name: Yesterday
      - entity: sensor.bedroom_thermostat_energy_last_7_days
        name: Last 7 Days

  - type: entities
    title: Status
    entities:
      - entity: binary_sensor.bedroom_thermostat_online
        name: Online
      - entity: binary_sensor.bedroom_thermostat_heating
        name: Heating
      - entity: sensor.bedroom_thermostat_sensor_mode
        name: Sensor Mode
```

### Automation Example

Example automation to retrieve and process schedule data:

```yaml
automation:
  - alias: "Get Thermostat Schedule on Demand"
    trigger:
      - platform: state
        entity_id: input_boolean.get_schedule_trigger
        to: "on"
    action:
      - service: ojmicroline_thermostat.get_schedule
        target:
          entity_id: climate.bedroom_thermostat
      - wait_for_trigger:
          - platform: event
            event_type: ojmicroline_thermostat_schedule_retrieved
        timeout: "00:00:10"
      - service: notify.mobile_app
        data:
          message: "Schedule retrieved: {{ trigger.event.data.schedule }}"
```

## Contributing

Please see [CONTRIBUTING](.github/CONTRIBUTING.md) and [CODE_OF_CONDUCT](.github/CODE_OF_CONDUCT.md) for details.

## References & Thanks

- https://community.home-assistant.io/t/mwd5-wifi-thermostat-oj-electronics-microtemp/445601
- https://mdapp.medium.com/the-android-emulator-and-charles-proxy-a-love-story-595c23484e02
- https://github.com/radubacaran/mwd5
- https://github.com/klaasnicolaas
- https://github.com/adamjernst
- https://github.com/ViPeR5000

[maintainability-shield]: https://api.codeclimate.com/v1/badges/d77f7409eb02e331261b/maintainability
[maintainability-url]: https://codeclimate.com/github/robbinjanssen/python-ojmicroline-thermostat
[maintenance-shield]: https://img.shields.io/maintenance/yes/2025.svg
[project-stage-shield]: https://img.shields.io/badge/project%20stage-stable-brightgreen.svg?style=for-the-badge

[hacs-url]: https://github.com/hacs/integration
[hacs-shield]: https://img.shields.io/badge/HACS-Default-orange.svg?style=for-the-badge

[ha-add-url]: https://my.home-assistant.io/redirect/config_flow_start/?domain=ojmicroline_thermostat
[ha-add-shield]: https://my.home-assistant.io/badges/config_flow_start.svg
