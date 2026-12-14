"""API client for HAmex integration."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from .const import API_DASHBOARD_URL, API_LOGIN_URL

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT = 10


class HAmexApiError(Exception):
    """Base exception for HAmex API errors."""


class HAmexAuthError(HAmexApiError):
    """Authentication error."""


class HAmexApiClient:
    """API client for Heizoel24 MEX dashboard."""

    def __init__(self, username: str, password: str, session: aiohttp.ClientSession) -> None:
        """Initialize the API client."""
        self._username = username
        self._password = password
        self._session = session
        self._authenticated = False

    async def authenticate(self) -> bool:
        """Authenticate with the API using cookie-based session."""
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._session.post(
                    API_LOGIN_URL,
                    json={
                        "Login": {
                            "UserName": self._username,
                            "Password": self._password,
                        }
                    },
                ) as response:
                    if response.status == 401:
                        raise HAmexAuthError("Invalid username or password")
                    response.raise_for_status()
                    data = await response.json()
        except aiohttp.ClientError as err:
            raise HAmexApiError(f"Connection error: {err}") from err
        except TimeoutError as err:
            raise HAmexApiError("Timeout during authentication") from err

        if not data.get("Success"):
            _LOGGER.debug("Login failed: %s", data)
            raise HAmexAuthError("Login failed")

        self._authenticated = True
        _LOGGER.debug("Successfully authenticated")
        return True

    async def _fetch_dashboard(self) -> tuple[int, dict[str, Any] | None]:
        """Fetch the dashboard; return status and JSON (None on 401)."""
        async with asyncio.timeout(REQUEST_TIMEOUT):
            async with self._session.get(API_DASHBOARD_URL) as response:
                if response.status == 401:
                    return response.status, None
                response.raise_for_status()
                return response.status, await response.json()

    async def get_dashboard_data(self) -> dict[str, Any]:
        """Get dashboard data from the API."""
        if not self._authenticated:
            await self.authenticate()

        try:
            status, data = await self._fetch_dashboard()
            if status == 401:
                _LOGGER.debug("Session expired, re-authenticating")
                self._authenticated = False
                await self.authenticate()
                status, data = await self._fetch_dashboard()
                if status == 401:
                    raise HAmexAuthError("Not authorized after re-authentication")
        except aiohttp.ClientError as err:
            raise HAmexApiError(f"Connection error: {err}") from err
        except TimeoutError as err:
            raise HAmexApiError("Timeout while fetching data") from err

        _LOGGER.debug("Successfully retrieved dashboard data")
        return data
