# Testing Quick Start Guide

This guide will help you quickly test the enhanced OJ Microline Thermostat integration once your hardware arrives.

## Prerequisites

- Home Assistant instance (version 2023.4 or later recommended)
- OJ Electronics MWD5-UA WiFi Thermostat
- Thermostat connected to internet
- API credentials (from OJ Electronics app)

## Installation

### Option 1: Manual Installation (Recommended for Testing)

```bash
# Copy the integration to your Home Assistant
cp -r custom_components/ojmicroline_thermostat \
  /path/to/homeassistant/config/custom_components/

# Restart Home Assistant
# via UI: Settings → System → Restart
# or via CLI: ha core restart
```

### Option 2: Development Installation

```bash
# Link directly for easy updates during testing
ln -s $(pwd)/custom_components/ojmicroline_thermostat \
  /path/to/homeassistant/config/custom_components/

# Restart Home Assistant
```

## Initial Setup

1. Navigate to **Settings → Devices & Services**
2. Click **+ Add Integration**
3. Search for **OJ Microline Thermostat**
4. Enter your credentials:
   - Username: (your OJ Electronics account)
   - Password: (your password)
   - API Key: `f219aab4-9ac0-4343-8422-b72203e2fac9` (public key)
   - Customer ID: `99` (default)
   - Model: Select your model (WD5 series for MWD5)

5. Click **Submit** and wait for discovery

## Quick Test Checklist

### ✅ Step 1: Verify Basic Entities (2 minutes)

Navigate to **Settings → Devices & Services → OJ Microline Thermostat**

Check that these entities exist:

- [ ] Climate: `climate.{thermostat_name}`
- [ ] Sensor: `sensor.{thermostat_name}_temperature_room`
- [ ] Sensor: `sensor.{thermostat_name}_temperature_floor`
- [ ] Sensor: `sensor.{thermostat_name}_energy_usage_total` ⭐ NEW
- [ ] Sensor: `sensor.{thermostat_name}_energy_today` ⭐ NEW
- [ ] Sensor: `sensor.{thermostat_name}_energy_yesterday` ⭐ NEW
- [ ] Sensor: `sensor.{thermostat_name}_energy_last_7_days` ⭐ NEW
- [ ] Binary Sensor: `binary_sensor.{thermostat_name}_online`
- [ ] Binary Sensor: `binary_sensor.{thermostat_name}_heating`

### ✅ Step 2: Test Get Schedule Service (2 minutes)

1. Go to **Developer Tools → Services**
2. Select service: `ojmicroline_thermostat.get_schedule`
3. Select your climate entity as target
4. Click **Call Service**

**Expected Result:**
- Service executes without error
- Check logs: Settings → System → Logs (search for "Schedule for")
- Event fired: Developer Tools → Events → Listen to Event: `ojmicroline_thermostat_schedule_retrieved`

**Quick Log Check:**
```bash
# In terminal with access to Home Assistant logs
tail -f /path/to/homeassistant/home-assistant.log | grep -i schedule
```

### ✅ Step 3: Test Update Schedule Service (5 minutes)

⚠️ **CAUTION**: This will modify your thermostat's schedule!

**Recommended**: First use get_schedule to save your current schedule, then test with a simple modification.

1. Go to **Developer Tools → Services**
2. Select service: `ojmicroline_thermostat.update_schedule`
3. Select your climate entity as target
4. Enter schedule data (example for Monday):

```yaml
schedule_data:
  Days:
    - WeekDayGrpNo: 1
      Events:
        - Clock: "06:00:00"
          Temperature: 2100
          Active: true
        - Clock: "08:00:00"
          Temperature: 1800
          Active: true
        - Clock: "17:00:00"
          Temperature: 2100
          Active: true
        - Clock: "23:00:00"
          Temperature: 1800
          Active: true
```

5. Click **Call Service**

**Expected Result:**
- Service executes without error
- Thermostat switches to "Schedule" mode
- Physical thermostat shows updated schedule
- Climate entity shows schedule preset mode

**Verify on Thermostat:**
- Check the physical thermostat interface
- Verify schedule matches what you sent

### ✅ Step 4: Test Energy Sensors (2 minutes)

1. Navigate to **Developer Tools → States**
2. Search for your energy sensors

**Check Values:**

| Sensor | Expected Value |
|--------|----------------|
| `energy_usage_total` | Cumulative total (e.g., 1234.5 kWh) |
| `energy_today` | Today's consumption (e.g., 3.2 kWh) |
| `energy_yesterday` | Yesterday's consumption (e.g., 4.1 kWh) |
| `energy_last_7_days` | Sum of 7 days (e.g., 25.3 kWh) |

**Validate Math:**
- `energy_today` should be ≤ `energy_last_7_days`
- All values should be ≥ 0 (if negative, it's an API bug - note it)

### ✅ Step 5: Test Energy Dashboard Integration (3 minutes)

1. Navigate to **Settings → Dashboards → Energy**
2. Click **Add Consumption**
3. Select **Individual Device**
4. Choose your thermostat
5. Select `sensor.{thermostat_name}_energy_usage_total`
6. Save

**Expected Result:**
- Sensor appears in energy dashboard
- Historical data visible (if available)
- Graph displays correctly

### ✅ Step 6: Create Test Automation (5 minutes)

Create an automation to retrieve schedule daily:

1. Go to **Settings → Automations & Scenes**
2. Click **+ Create Automation**
3. Choose **Start with an empty automation**

```yaml
alias: Daily Schedule Backup
description: Retrieve thermostat schedule daily
trigger:
  - platform: time
    at: "03:00:00"
action:
  - service: ojmicroline_thermostat.get_schedule
    target:
      entity_id: climate.{your_thermostat}
  - wait_for_trigger:
      - platform: event
        event_type: ojmicroline_thermostat_schedule_retrieved
    timeout: "00:00:10"
  - service: persistent_notification.create
    data:
      title: Schedule Retrieved
      message: "Schedule backed up: {{ trigger.event.data.schedule }}"
mode: single
```

**Test Immediately:**
- Click the **Run** button
- Check for notification
- Verify no errors in logs

### ✅ Step 7: Test Lovelace Card (3 minutes)

1. Add the example card to your dashboard
2. Go to your dashboard in edit mode
3. Add a **Manual Card**
4. Paste this configuration:

```yaml
type: vertical-stack
cards:
  - type: thermostat
    entity: climate.{your_thermostat}
    name: My Thermostat

  - type: entities
    title: Energy Usage
    entities:
      - entity: sensor.{your_thermostat}_energy_today
        name: Today
      - entity: sensor.{your_thermostat}_energy_yesterday
        name: Yesterday
      - entity: sensor.{your_thermostat}_energy_last_7_days
        name: Last 7 Days
```

**Expected Result:**
- Card displays correctly
- All values are visible
- Clicking entities shows history graphs

## Common Issues & Quick Fixes

### Issue: Services Not Available

**Quick Fix:**
```bash
# Restart Home Assistant
ha core restart

# Or via UI: Settings → System → Restart
```

### Issue: Energy Sensors Show 0.0

**Possible Causes:**
- New thermostat (no history yet)
- WG4 model (may not support energy)
- Wait 60 seconds for first data update

**Quick Check:**
```bash
# Check coordinator data in logs
tail -f home-assistant.log | grep -i energy
```

### Issue: Schedule Update Fails

**Quick Checklist:**
1. Is thermostat online? Check `binary_sensor.{name}_online`
2. Is schedule format correct? (Temperature in centidegrees, Clock format)
3. Check logs for specific error message

**Debug Command:**
```bash
# Watch logs while calling service
tail -f home-assistant.log | grep -E "(schedule|error|ERROR)"
```

### Issue: Event Not Received

**Quick Fix:**
1. Increase timeout in automation to 30 seconds
2. Check Developer Tools → Events manually
3. Verify service executed without error first

## Quick Validation Commands

### Check Entity States
```python
# In Home Assistant's Developer Tools → Template
{{ states('sensor.{your_thermostat}_energy_today') }}
{{ states('sensor.{your_thermostat}_energy_yesterday') }}
```

### List All Entities
```bash
# Via CLI
ha states list | grep ojmicroline
```

### Check Logs for Errors
```bash
# Last 50 lines with errors
tail -50 home-assistant.log | grep -i error
```

### Verify Services Registered
```bash
# Via CLI
ha services list | grep ojmicroline
```

## Performance Baseline

Record these for comparison:

- **Coordinator Update Time**: Should be ~60 seconds
- **Service Call Response**: Should be < 5 seconds
- **Memory Usage**: Check in System → Settings → System
- **Log Errors**: Should be zero under normal operation

## Success Criteria

Your implementation is working correctly if:

- [x] All new energy sensors show valid data
- [x] `get_schedule` service works and returns schedule
- [x] `update_schedule` service works and modifies thermostat
- [x] Energy Dashboard integration works
- [x] No errors in logs during normal operation
- [x] Services appear in Developer Tools
- [x] Automations can use services successfully
- [x] Lovelace cards display correctly

## Next Steps After Testing

### If Everything Works:

1. **Restore Original Schedule** (if you modified it)
2. **Document Any Issues** encountered
3. **Consider Contributing** the changes back to the community
4. **Set Up Your Automations** for real use

### If Issues Found:

1. **Check IMPLEMENTATION_SUMMARY.md** troubleshooting section
2. **Review Logs** for error details
3. **Check DEVELOPER_GUIDE.md** for technical details
4. **Document the Issue** with:
   - Error message
   - Steps to reproduce
   - Expected vs actual behavior
   - Log excerpts

## Getting Help

1. **Check Logs First**: Settings → System → Logs
2. **Review Documentation**:
   - README.md - User guide
   - IMPLEMENTATION_SUMMARY.md - Testing details
   - DEVELOPER_GUIDE.md - Technical details
3. **Community Resources**:
   - Home Assistant Community Forum
   - GitHub Issues (if contributing back)

## Test Results Template

Copy this to track your testing:

```
## Test Results - OJ Microline Enhanced Integration

**Date**:
**Home Assistant Version**:
**Thermostat Model**:
**Integration Version**: 1.4.0

### Entity Creation
- [ ] Climate entity created
- [ ] All temperature sensors created
- [ ] All energy sensors created (4 total)
- [ ] All binary sensors created

### Service Testing
- [ ] get_schedule service works
- [ ] update_schedule service works
- [ ] Schedule updates reflect on thermostat
- [ ] Events fire correctly

### Energy Monitoring
- [ ] Energy sensors show values
- [ ] Values are reasonable
- [ ] Energy Dashboard integration works
- [ ] Historical data visible

### Integration Testing
- [ ] Automations work
- [ ] Lovelace cards work
- [ ] No errors in logs
- [ ] Performance acceptable

### Issues Found
1.
2.
3.

### Notes
-
-
```

---

**Estimated Total Testing Time**: 30-45 minutes

Good luck with testing! 🚀
