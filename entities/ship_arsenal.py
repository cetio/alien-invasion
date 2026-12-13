"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The ship's weapon loadout.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-13
"""
from typing import TYPE_CHECKING

import pygame

from entities.ship_projectile import ShipProjectile

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class ShipArsenal:
    """Manages the ship's live bullets."""

    def __init__(self, game: "AlienInvasion") -> None:
        """Create an empty arsenal."""
        self.game = game
        self.settings = game.settings
        self.bullets = pygame.sprite.Group()
        self.reset()

    def reset(self) -> None:
        """Start each level with a cool laser and no shots in flight."""
        self.bullets.empty()
        self.heat = 0.0
        self.overheated = False

    def heat_color(self) -> tuple[int, int, int]:
        """Warn the player before the laser overheats."""
        if self.overheated:
            return self.settings.overheat_color

        if self.heat >= self.settings.max_heat * self.settings.heat_warning_ratio:
            return self.settings.warning_color

        return self.settings.laser_color

    def fire_bullet(self) -> bool:
        """Allow the last shot to push the laser into overheat."""
        if self.overheated:
            return False

        self.heat += self.settings.heat_per_shot

        if self.heat >= self.settings.max_heat:
            self.heat = self.settings.max_heat
            self.overheated = True

        color = self.heat_color()
        tint = None if color == self.settings.laser_color else color
        self.bullets.add(ShipProjectile(self.game, tint))
        return True

    def update_arsenal(self, dt: float) -> None:
        """Cool the laser and move the shots in flight."""
        self._cool_laser(dt)
        self.bullets.update(dt)
        self._remove_bullets_off_screen()

    def _cool_laser(self, dt: float) -> None:
        """Reduce laser heat over time and clear overheat when fully cooled."""
        rate = self.settings.cooling_rate
        if self.overheated:
            rate = self.settings.overheat_cooling_rate

        self.heat = max(0, self.heat - rate * dt)
        if self.heat == 0:
            self.overheated = False

    def _remove_bullets_off_screen(self) -> None:
        """Remove bullets that have gone off the top of the screen."""
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

    def draw(self) -> None:
        """Draw each bullet in the arsenal."""
        for bullet in self.bullets:
            bullet.draw()
