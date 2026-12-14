"""Unit tests for device filtering and media type inference.

Run with: .venv/bin/python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from pyatv.const import DeviceModel

sys.path.insert(0, str(Path(__file__).parent.parent))

from nowplaying_multi import get_device_model_text, infer_media_type


def info(model, raw_model):
    """Stand-in for pyatv's DeviceInfo with just the fields we read."""
    return SimpleNamespace(model=model, raw_model=raw_model)


class GetDeviceModelTextTests(unittest.TestCase):
    def test_known_apple_tv_uses_enum_name(self):
        self.assertEqual(
            get_device_model_text(info(DeviceModel.AppleTV4KGen3, "AppleTV14,1")),
            "AppleTV4KGen3",
        )

    def test_known_homepod_uses_enum_name(self):
        self.assertEqual(
            get_device_model_text(info(DeviceModel.HomePodMini, "AudioAccessory5,1")),
            "HomePodMini",
        )

    def test_unrecognised_apple_tv_falls_back_to_raw_model(self):
        self.assertEqual(
            get_device_model_text(info(DeviceModel.Unknown, "AppleTV18,1")),
            "AppleTV18,1",
        )

    def test_unrecognised_homepod_falls_back_to_raw_model(self):
        self.assertEqual(
            get_device_model_text(info(DeviceModel.Unknown, "AudioAccessory9,1")),
            "AudioAccessory9,1",
        )

    def test_macs_and_other_speakers_are_excluded(self):
        for raw in ("Mac17,14", "iMac21,1", "Move", "Arc", "Roam"):
            with self.subTest(raw=raw):
                self.assertIsNone(get_device_model_text(info(DeviceModel.Unknown, raw)))

    def test_missing_info_is_excluded(self):
        self.assertIsNone(get_device_model_text(None))
        self.assertIsNone(get_device_model_text(info(None, None)))
        self.assertIsNone(get_device_model_text(info(DeviceModel.Unknown, None)))
        self.assertIsNone(get_device_model_text(info(DeviceModel.Unknown, "")))


class InferMediaTypeTests(unittest.TestCase):
    def test_known_media_type_is_kept(self):
        self.assertEqual(infer_media_type("Music", "AppleTV4KGen3"), "Music")
        self.assertEqual(infer_media_type("Video", "HomePodMini"), "Video")

    def test_unknown_on_apple_tv_becomes_video(self):
        self.assertEqual(infer_media_type("Unknown", "AppleTV4KGen3"), "Video")
        self.assertEqual(infer_media_type(None, "AppleTV18,1"), "Video")

    def test_unknown_on_homepod_becomes_music(self):
        self.assertEqual(infer_media_type("Unknown", "HomePodGen2"), "Music")
        self.assertEqual(infer_media_type(None, "AudioAccessory9,1"), "Music")

    def test_unknown_without_device_model_is_unchanged(self):
        self.assertEqual(infer_media_type("Unknown", None), "Unknown")
        self.assertIsNone(infer_media_type(None, None))


if __name__ == "__main__":
    unittest.main()
