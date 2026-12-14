"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Integration tests for gameplay flow, collisions, and entity behavior.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-13
"""
import unittest
from unittest.mock import patch

import pygame

from alien_invasion import AlienInvasion


class AlienInvasionTests(unittest.TestCase):
    """Integration tests for game loop, laser cooling, and collisions."""

    def setUp(self) -> None:
        """Initialize a headless game instance for each test."""
        drivers = {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}
        self.enterContext(patch.dict("os.environ", drivers))
        self.addCleanup(pygame.quit)

        self.game = AlienInvasion()

    def test_space_starts_game_then_fires(self) -> None:
        """Verify Space starts the menu run before firing a shot."""
        space = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)

        self.game._check_keydown_events(space)
        self.assertTrue(self.game.active)
        self.assertFalse(self.game.arsenal.bullets)

        self.game._check_keydown_events(space)
        self.assertEqual(len(self.game.arsenal.bullets), 1)

    def test_losing_last_ship_ends_game(self) -> None:
        """Verify colliding on the last life ends the active run."""
        self.game._check_button_clicked(self.game.play_button.rect.center)
        self.assertTrue(self.game.active)

        self.game.game_stats.ships_left = 1
        alien = next(iter(self.game.alien_fleet.fleet))
        alien.rect.center = self.game.ship.rect.center
        self.game._check_collisions()

        self.assertFalse(self.game.active)

    def test_overheated_laser_has_to_cool_down(self) -> None:
        """Verify overheating locks firing until the laser cools to zero."""
        self.game._restart_game()
        ship = self.game.ship

        for _ in range(5):
            self.assertTrue(ship.fire())
        self.assertFalse(ship.fire())

        ship.update(1)
        self.assertFalse(ship.fire())

        ship.update(2)
        self.assertTrue(ship.fire())

    def _shoot(self, alien: pygame.sprite.Sprite) -> None:
        """Fire a bullet directly into the target alien and process hits."""
        self.game.ship.fire()
        bullet = next(iter(self.game.arsenal.bullets))
        bullet.rect.center = alien.rect.center
        self.game._check_collisions()

    def test_shield_takes_two_hits(self) -> None:
        """Verify shield aliens survive one hit and die on the second."""
        self.game._restart_game()
        shield = next(iter(self.game.alien_fleet.shields))

        self._shoot(shield)
        self.assertTrue(shield.alive())
        self.assertEqual(self.game.game_stats.score, 0)

        self._shoot(shield)
        self.assertFalse(shield.alive())
        points = self.game.settings.alien_points
        self.assertEqual(self.game.game_stats.score, points)


if __name__ == '__main__':
    unittest.main()
