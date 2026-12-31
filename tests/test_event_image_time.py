"""The "Last event" image is stamped with the time the picture was taken."""

# ruff: noqa: INP001, D101, D102, SLF001, PT009

import unittest
from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock

from custom_components.eufy_sdk.image import EufySdkEventImage
from tests.test_last_screen import _coordinator

TAKEN = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def _image() -> EufySdkEventImage:
    hass = Mock()
    image = EufySdkEventImage(
        hass, _coordinator({"CAM1": {"stream": "CAM1"}}), "CAM1", "bridge", 3000
    )
    image.hass = hass
    image.async_write_ha_state = Mock()
    return image


class EventImageTimeTest(unittest.IsolatedAsyncioTestCase):
    async def test_the_bridge_time_is_used(self) -> None:
        image = _image()
        image._fetch = AsyncMock(return_value=(b"a", TAKEN))
        await image._refresh()
        self.assertEqual(image.image_last_updated, TAKEN)

    async def test_without_a_time_the_fetch_time_is_used_and_kept(self) -> None:
        image = _image()
        image._fetch = AsyncMock(return_value=(b"a", None))
        await image._refresh()
        first = image.image_last_updated
        await image._refresh()
        self.assertGreater(first, TAKEN)
        self.assertEqual(image.image_last_updated, first)
        image.async_write_ha_state.assert_called_once()

    async def test_a_time_learned_later_replaces_the_fetch_time(self) -> None:
        image = _image()
        image._fetch = AsyncMock(return_value=(b"a", None))
        await image._refresh()
        image._fetch = AsyncMock(return_value=(b"a", TAKEN))
        await image._refresh()
        self.assertEqual(image.image_last_updated, TAKEN)
