"""Data update coordinator for the HAmex integration."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import HAmexApiClient, HAmexApiError, HAmexAuthError
from .const import (
    DOMAIN,
    STORAGE_VERSION,
    UPDATE_INTERVAL,
    USAGE_IDLE_HOURS,
    VOLUME_CHANGE_TOLERANCE,
)

_LOGGER = logging.getLogger(__name__)

type HAmexConfigEntry = ConfigEntry[HAmexDataUpdateCoordinator]


class HAmexDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching HAmex data."""

    config_entry: HAmexConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: HAmexConfigEntry, client: HAmexApiClient
    ) -> None:
        """Initialize."""
        self.client = client
        self._store: Store = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}.volume"
        )
        # sensor_id -> {"volume": last significantly changed volume, "since": ISO timestamp}
        self._volume_anchors: dict[str, dict[str, Any]] | None = None

        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=UPDATE_INTERVAL),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from API."""
        try:
            data = await self.client.get_dashboard_data()
        except HAmexAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except HAmexApiError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err

        await self._async_apply_idle_usage(data)
        return data

    async def _async_apply_idle_usage(self, data: dict[str, Any]) -> None:
        """Add EffectiveUsage per tank: 0 if the volume has not changed recently."""
        if not data or "Items" not in data:
            return

        if self._volume_anchors is None:
            self._volume_anchors = await self._store.async_load() or {}

        now = dt_util.utcnow()
        idle_after = timedelta(hours=USAGE_IDLE_HOURS)
        changed = False

        for tank in data["Items"]:
            volume = tank.get("CurrentVolume")
            if volume is None:
                tank["EffectiveUsage"] = tank.get("Usage")
                continue

            key = str(tank.get("SensorId"))
            anchor = self._volume_anchors.get(key)
            since = dt_util.parse_datetime(anchor["since"]) if anchor else None

            if since is None or abs(volume - anchor["volume"]) > VOLUME_CHANGE_TOLERANCE:
                anchor = {"volume": volume, "since": now.isoformat()}
                self._volume_anchors[key] = anchor
                since = now
                changed = True

            idle = now - since >= idle_after
            tank["VolumeUnchangedSince"] = anchor["since"]
            tank["UsageIdle"] = idle
            tank["EffectiveUsage"] = 0.0 if idle else tank.get("Usage")

        if changed:
            self._store.async_delay_save(lambda: self._volume_anchors, 10)
