"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The alien fleet's weapon loadout.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
from typing import TYPE_CHECKING

import pygame

from entities.alien_projectile import AlienProjectile

if TYPE_CHECKING:
    from entities.alien import SpitfireAlien
    from entities.alien_fleet import AlienFleet


class AlienArsenal:
    """Manages the fleet's live bullets and firing interval."""

    def __init__(self, fleet: "AlienFleet") -> None:
        """Create an empty arsenal for the fleet."""
        self.fleet = fleet
        self.game = fleet.game
        self.settings = self.game.settings
        self.bullets = pygame.sprite.Group()
        self.last_fire = pygame.time.get_ticks()

    def fire_bullet(self, alien: "SpitfireAlien") -> None:
        """Pause the firing spitfire just long enough to clear the shot."""
        now = pygame.time.get_ticks()
        if now - self.last_fire < self.settings.alien_fire_interval:
            return

        if len(self.bullets) >= self.settings.alien_bullet_amount:
            return

        self.bullets.add(AlienProjectile(alien))
        self.game.laser_sound.play()

        self.last_fire = now
        alien.paused_until = now + self.settings.alien_fire_pause

    def update_arsenal(self, dt: float) -> None:
        """Move the fleet's shots down the screen."""
        self.bullets.update(dt)
        self._remove_bullets_off_screen()

    def _remove_bullets_off_screen(self) -> None:
        """Remove bullets that have gone off the bottom of the screen."""
        for bullet in self.bullets.copy():
            if bullet.rect.top >= self.settings.screen_h:
                self.bullets.remove(bullet)

    def reset(self) -> None:
        """Clear bullets and restart the firing interval for a new fleet."""
        self.bullets.empty()
        self.last_fire = pygame.time.get_ticks()

    def draw(self) -> None:
        """Draw each bullet in the arsenal."""
        for bullet in self.bullets:
            bullet.draw()
