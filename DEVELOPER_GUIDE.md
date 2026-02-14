# Developer Guide

This guide provides information for developers working on the OJ Microline Thermostat integration.

## Architecture Overview

The integration follows Home Assistant's recommended architecture patterns:

### Components

1. **API Client** (`api.py`)
   - Wrapper around the `ojmicroline-thermostat` Python library
   - Handles API authentication and requests
   - Supports multiple thermostat models (WD5, WG4 series)

2. **Data Coordinator** (`coordinator.py`)
   - Manages data updates from the API
   - Implements 60-second polling interval
   - Provides centralized data management for all entities

3. **Platforms**
   - `climate.py` - Climate entities for temperature control
   - `sensor.py` - Temperature, energy, and status sensors
   - `binary_sensor.py` - Binary status indicators

4. **Config Flow** (`config_flow.py`)
   - UI-based configuration
   - Supports multiple thermostat models
   - Validates credentials during setup

5. **Services** (`__init__.py`)
   - Custom services for schedule management
   - `get_schedule` - Retrieve current schedule
   - `update_schedule` - Modify thermostat schedule

## Development Setup

### Prerequisites

```bash
# Clone the repository
git clone https://github.com/robbinjanssen/home-assistant-ojmicroline-thermostat.git
cd home-assistant-ojmicroline-thermostat

# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

### Local Testing

1. **Set up a development Home Assistant instance:**

```bash
# Create a virtual environment
python3 -m venv ha-dev
source ha-dev/bin/activate

# Install Home Assistant
pip install homeassistant

# Create config directory
mkdir -p ~/.homeassistant/custom_components
```

2. **Copy the integration:**

```bash
cp -r custom_components/ojmicroline_thermostat \
  ~/.homeassistant/custom_components/
```

3. **Start Home Assistant:**

```bash
hass -c ~/.homeassistant
```

4. **Configure the integration:**
   - Navigate to Settings → Devices & Services
   - Click "Add Integration"
   - Search for "OJ Microline Thermostat"
   - Enter your credentials

## API Reference

### OJ Microline API

The integration uses the `ojmicroline-thermostat` Python library which communicates with the OJ Electronics cloud API:

- **Endpoint**: `https://ocd5.azurewebsites.net:443`
- **Authentication**: Session-based with API key
- **Update Method**: Polling (60 seconds)

### Key API Endpoints

1. **Login**: `api/UserProfile/SignIn`
   - Authenticates and returns a session ID
   - Session is valid for ~300 requests

2. **Get Thermostats**: `api/Group/GroupContents`
   - Returns all thermostats and their current state
   - Includes schedule data

3. **Update Regulation Mode**: `api/Group/UpdateGroup`
   - Sets thermostat mode and temperature
   - Includes schedule data when updating

4. **Get Energy Usage**: `api/EnergyUsage/GetEnergyUsage`
   - Returns energy consumption data
   - Provides 7 days of historical data

### Schedule Data Structure

The API uses the following format for schedule data:

```json
{
  "Days": [
    {
      "WeekDayGrpNo": 1,
      "Events": [
        {
          "Clock": "06:00:00",
          "Temperature": 2100,
          "Active": true
        }
      ]
    }
  ]
}
```

**Important Notes:**
- `WeekDayGrpNo`: 0=Sunday, 1=Monday, 2=Tuesday, etc.
- `Temperature`: In centidegrees (multiply °C by 100)
- `Clock`: 24-hour format "HH:MM:SS"
- `Active`: Boolean indicating if event is enabled

## Extending the Integration

### Adding New Sensors

To add a new sensor, modify `sensor.py`:

```python
OJMicrolineSensorInfo(
    SensorEntityDescription(
        name="My New Sensor",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        key="my_sensor",
    ),
    value_getter=lambda thermostat: thermostat.my_sensor_value,
)
```

### Adding New Services

To add a new service:

1. Define the service in `services.yaml`:

```yaml
my_service:
  name: My Service
  description: Description of what it does
  target:
    entity:
      domain: climate
      integration: ojmicroline_thermostat
  fields:
    parameter:
      name: Parameter Name
      description: Parameter description
      required: true
      selector:
        text:
```

2. Implement the handler in `__init__.py`:

```python
async def async_my_service(call: ServiceCall) -> None:
    """Handle my_service call."""
    entity_ids = call.data.get(ATTR_ENTITY_ID)
    parameter = call.data.get("parameter")

    # Implementation here
    pass

hass.services.async_register(
    DOMAIN,
    "my_service",
    async_my_service,
    schema=None,
)
```

## Testing

### Unit Tests

Run the test suite:

```bash
pytest tests/
```

### Integration Tests

Test with real hardware:

1. Configure the integration with your thermostat
2. Test all services and entities
3. Monitor logs for errors: `tail -f ~/.homeassistant/home-assistant.log`

### Pre-commit Checks

The project uses pre-commit hooks for code quality:

```bash
# Run all checks
pre-commit run --all-files

# Individual checks
ruff check .
mypy ojmicroline_thermostat/
```

## Known Issues and Quirks

### API Quirks

1. **Date Format**: Energy usage requires requesting "tomorrow's date" to get today's data
2. **Delay After Updates**: 2-second delay needed after updates for backend propagation
3. **Negative Values**: Energy values may occasionally go negative (API bug)
4. **Session Limits**: Sessions expire after ~300 requests

### Integration Limitations

1. **No WebSocket Support**: Integration uses polling (60 seconds)
2. **HVAC Mode**: Only HEAT mode supported
3. **Schedule Updates**: Changing schedule requires setting thermostat to schedule mode
4. **Rate Limiting**: No built-in rate limiting protection

## API Client Library

The integration depends on the `ojmicroline-thermostat` Python library:

- **Repository**: https://github.com/robbinjanssen/python-ojmicroline-thermostat
- **Version**: 3.3.0
- **License**: MIT

### Extending the Library

If you need to add API functionality not currently supported:

1. Fork the library repository
2. Add new methods to the appropriate API class (WD5API or WG4API)
3. Update the OJMicrolineAPI protocol if needed
4. Submit a pull request
5. Update the integration's dependency version

Example of adding a new API method:

```python
# In wd5.py
async def get_detailed_energy(self, thermostat_id: str, start_date: str, end_date: str) -> dict:
    """Get detailed energy usage for a date range."""
    data = await self._request(
        "api/EnergyUsage/GetDetailedUsage",
        method=hdrs.METH_POST,
        params={"sessionid": self.__session_id},
        body={
            "ThermostatID": thermostat_id,
            "StartDate": start_date,
            "EndDate": end_date,
        },
    )
    return self.parse_detailed_energy_response(data)
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING](.github/CONTRIBUTING.md) for details.

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Run pre-commit checks
6. Submit a pull request

### Code Style

- Follow PEP 8
- Use type hints
- Add docstrings to all functions
- Keep functions focused and small
- Use descriptive variable names

## Resources

- [Home Assistant Developer Docs](https://developers.home-assistant.io/)
- [OJ Electronics Community Thread](https://community.home-assistant.io/t/mwd5-wifi-thermostat-oj-electronics-microtemp/445601)
- [Python ojmicroline-thermostat Library](https://github.com/robbinjanssen/python-ojmicroline-thermostat)

## Support

For issues and feature requests, please use the [GitHub issue tracker](https://github.com/robbinjanssen/home-assistant-ojmicroline-thermostat/issues).
