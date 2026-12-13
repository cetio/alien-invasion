"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The player's ship.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-13
"""
from typing import TYPE_CHECKING

import pygame

from entity import Entity

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion
    from entities.ship_arsenal import ShipArsenal


class Ship(Entity):
    """The player ship entity class."""

    def __init__(self, game: "AlienInvasion", arsenal: "ShipArsenal") -> None:
        """Initialize the ship and set its starting position."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.arsenal = arsenal
        self.layer = 1
        self.priority = 1

        size = (self.settings.ship_w, self.settings.ship_h)
        image = pygame.image.load(self.settings.ship_file)
        self.image = pygame.transform.scale(image, size)
        self.rect = self.image.get_rect()
        self.boundaries = game.screen.get_rect()

        self.reset()
        self.center_ship()

    def reset(self) -> None:
        """Clear movement and protection for a new game."""
        self.moving_right = False
        self.moving_left = False
        self.protected_until = 0
        self.outline_color = None

    def center_ship(self) -> None:
        """Position the ship horizontally centered near the bottom edge."""
        bottom = self.boundaries.bottom - self.settings.ship_bottom_margin
        self.rect.midbottom = (self.boundaries.centerx, bottom)
        self.x = float(self.rect.x)

    def update(self, dt: float) -> None:
        """Move the ship and its shots."""
        if self.protected_until and pygame.time.get_ticks() >= self.protected_until:
            self.protected_until = 0
            self.outline_color = None

        self._update_ship_movement(dt)
        self.arsenal.update_arsenal(dt)

    def _update_ship_movement(self, dt: float) -> None:
        """Update the ship's position based on the movement flags."""
        step = self.settings.ship_speed * dt
        if self.moving_right:
            self.x += step
        if self.moving_left:
            self.x -= step

        right = self.boundaries.width - self.rect.width
        self.x = max(0, min(self.x, right))
        self.rect.x = round(self.x)

    def fire(self) -> bool:
        """Attempt to fire a laser shot from the ship's arsenal."""
        return self.arsenal.fire_bullet()

    def check_collisions(self, other_group, dokill: bool = False) -> bool:
        """Return whether an unprotected ship collides with another sprite."""
        hit = pygame.sprite.spritecollideany(self, other_group)
        if hit is None:
            return False

        if dokill:
            hit.kill()

        if pygame.time.get_ticks() < self.protected_until:
            return False

        if self.game.game_stats.ships_left > 1:
            self.game.explode(self.rect.clip(hit.rect).center)

        return True

    def protect(self) -> None:
        """Give the ship a brief protection period after losing a life."""
        now = pygame.time.get_ticks()
        self.protected_until = now + self.settings.ship_protection_duration
        self.outline_color = self.settings.shield_color

    def draw(self) -> None:
        """Draw the ship's active shots and the ship while lives remain."""
        self.arsenal.draw()

        if self.game.game_stats.ships_left:
            super().draw()
