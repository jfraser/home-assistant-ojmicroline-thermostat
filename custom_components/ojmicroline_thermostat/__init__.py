"""OJMicroline Thermostat platform configuration."""

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ENTITY_ID, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_platform

from .const import CONF_MODEL, CONFIG_FLOW_VERSION, DOMAIN, MODEL_WD5_SERIES
from .coordinator import OJMicrolineDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.CLIMATE,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up OJMicroline as config entry.

    Args:
    ----
        hass: The HomeAssistant instance.
        entry: The ConfigEntry containing the user input.

    Returns:
    -------
        Return true after setting up.

    """
    hass.data.setdefault(DOMAIN, {})

    coordinator = OJMicrolineDataUpdateCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register services
    await _async_register_services(hass)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry.

    Args:
    ----
        hass: The HomeAssistant instance.
        entry: The ConfigEntry containing the user input.

    Returns:
    -------
        Return true if unload was successful, false otherwise.

    """
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Migrate config entries from previous versions."""
    if config_entry.version > CONFIG_FLOW_VERSION:
        return False  # Downgrade from future version

    if config_entry.version == 1:
        # Version 1 only supported WD5; version 2 requires CONF_MODEL
        config_entry.version = CONFIG_FLOW_VERSION
        hass.config_entries.async_update_entry(
            config_entry,
            data={
                CONF_MODEL: MODEL_WD5_SERIES,
                **config_entry.data,
            },
        )

    return True


async def _async_register_services(hass: HomeAssistant) -> None:
    """Register services for the OJ Microline Thermostat integration.

    Args:
    ----
        hass: The HomeAssistant instance.

    """
    # Only register services once
    if hass.services.has_service(DOMAIN, "get_schedule"):
        return

    async def async_get_schedule_service(call: ServiceCall) -> None:
        """Handle get_schedule service call.

        Args:
        ----
            call: The service call data.

        """
        entity_ids = call.data.get(ATTR_ENTITY_ID)
        if not entity_ids:
            _LOGGER.error("No entity_id provided for get_schedule service")
            raise HomeAssistantError("No entity_id provided")

        for entity_id in entity_ids:
            climate_entity = hass.data["climate"].get_entity(entity_id)
            if not climate_entity:
                _LOGGER.error("Climate entity %s not found", entity_id)
                continue

            if not hasattr(climate_entity, "coordinator"):
                _LOGGER.error("Entity %s does not have coordinator", entity_id)
                continue

            coordinator = climate_entity.coordinator
            thermostat = coordinator.data.get(climate_entity.idx)

            if not thermostat:
                _LOGGER.error("Thermostat data not found for %s", entity_id)
                continue

            schedule = thermostat.schedule
            if schedule:
                _LOGGER.info("Schedule for %s: %s", entity_id, schedule)
                # Fire an event with the schedule data
                hass.bus.async_fire(
                    f"{DOMAIN}_schedule_retrieved",
                    {
                        "entity_id": entity_id,
                        "schedule": schedule,
                    },
                )
            else:
                _LOGGER.warning("No schedule data available for %s", entity_id)

    async def async_update_schedule_service(call: ServiceCall) -> None:
        """Handle update_schedule service call.

        Args:
        ----
            call: The service call data.

        """
        entity_ids = call.data.get(ATTR_ENTITY_ID)
        schedule_data = call.data.get("schedule_data")

        if not entity_ids:
            _LOGGER.error("No entity_id provided for update_schedule service")
            raise HomeAssistantError("No entity_id provided")

        if not schedule_data:
            _LOGGER.error("No schedule_data provided for update_schedule service")
            raise HomeAssistantError("No schedule_data provided")

        for entity_id in entity_ids:
            climate_entity = hass.data["climate"].get_entity(entity_id)
            if not climate_entity:
                _LOGGER.error("Climate entity %s not found", entity_id)
                continue

            if not hasattr(climate_entity, "coordinator"):
                _LOGGER.error("Entity %s does not have coordinator", entity_id)
                continue

            coordinator = climate_entity.coordinator
            thermostat = coordinator.data.get(climate_entity.idx)

            if not thermostat:
                _LOGGER.error("Thermostat data not found for %s", entity_id)
                continue

            # Update the thermostat's schedule by setting it to schedule mode
            # with the new schedule data
            try:
                # Update the thermostat object with new schedule
                thermostat.schedule = schedule_data

                # Send the update to the API by setting regulation mode
                # This will include the updated schedule
                from ojmicroline_thermostat.const import REGULATION_SCHEDULE

                success = await coordinator.api.set_regulation_mode(
                    thermostat,
                    REGULATION_SCHEDULE,
                )

                if success:
                    _LOGGER.info("Successfully updated schedule for %s", entity_id)
                    # Request a refresh to get updated data
                    await coordinator.async_request_refresh()
                else:
                    _LOGGER.error("Failed to update schedule for %s", entity_id)
                    raise HomeAssistantError(f"Failed to update schedule for {entity_id}")

            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Error updating schedule for %s: %s", entity_id, err)
                raise HomeAssistantError(
                    f"Error updating schedule for {entity_id}: {err}"
                ) from err

    hass.services.async_register(
        DOMAIN,
        "get_schedule",
        async_get_schedule_service,
        schema=None,
    )

    hass.services.async_register(
        DOMAIN,
        "update_schedule",
        async_update_schedule_service,
        schema=None,
    )
