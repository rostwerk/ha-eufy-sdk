"""The latest picture is the newer of the last event and the last screen."""

# ruff: noqa: INP001, D101, D102, SLF001, PT009

import unittest
from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock, patch

from custom_components.eufy_sdk.image import (
    EufySdkEventImage,
    EufySdkLatestPictureImage,
)
from tests.test_last_screen import _coordinator

OLD = datetime(2026, 1, 1, tzinfo=UTC)
NEW = datetime(2026, 1, 2, tzinfo=UTC)


async def _pick(event: tuple | None, screen: tuple | None) -> tuple | None:
    hass = Mock()
    image = EufySdkLatestPictureImage(
        hass, _coordinator({"CAM1": {"stream": "CAM1"}}), "CAM1", "bridge", 3000
    )
    answers = {image._url: event, image._screen_url: screen}
    with patch.object(
        EufySdkEventImage, "_fetch", new_callable=AsyncMock, side_effect=answers.get
    ):
        return await image._fetch(image._url)


class LatestPictureTest(unittest.IsolatedAsyncioTestCase):
    async def test_the_newer_picture_wins(self) -> None:
        self.assertEqual(await _pick((b"e", OLD), (b"s", NEW)), (b"s", NEW))
        self.assertEqual(await _pick((b"e", NEW), (b"s", OLD)), (b"e", NEW))

    async def test_a_known_time_beats_an_unknown_one(self) -> None:
        self.assertEqual(await _pick((b"e", None), (b"s", OLD)), (b"s", OLD))
        self.assertEqual(await _pick((b"e", OLD), (b"s", None)), (b"e", OLD))

    async def test_without_times_or_with_one_picture(self) -> None:
        self.assertEqual(await _pick((b"e", None), (b"s", None)), (b"e", None))
        self.assertEqual(await _pick(None, (b"s", None)), (b"s", None))
        self.assertEqual(await _pick((b"e", None), None), (b"e", None))
        self.assertIsNone(await _pick(None, None))
