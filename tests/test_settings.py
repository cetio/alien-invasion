"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Tests for resettable settings and difficulty scaling.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-03
"""
import unittest

from settings import Settings


class SettingsTests(unittest.TestCase):

    def test_reset_difficulty(self) -> None:
        settings = Settings()
        speed = settings.fleet_speed

        settings.increase_difficulty()
        self.assertGreater(settings.fleet_speed, speed)

        settings.initialize_dynamic_settings()
        self.assertEqual(settings.fleet_speed, speed)


if __name__ == '__main__':
    unittest.main()
