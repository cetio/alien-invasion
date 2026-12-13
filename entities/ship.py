"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The player's ship.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion
    from entities.ship_arsenal import ShipArsenal


class Ship:
    """The player ship entity class."""

    def __init__(self, game: "AlienInvasion", arsenal: "ShipArsenal") -> None:
        """Initialize the ship and set its starting position."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.arsenal = arsenal
        self.layer = 1
        self.priority = 1

        self.image = pygame.image.load(self.settings.ship_file)
        self.image = pygame.transform.scale(
            self.image, (self.settings.ship_w, self.settings.ship_h))

        self.rect = self.image.get_rect()
        self.boundaries = game.screen.get_rect()
        self._center_ship()

        self.moving_right = False
        self.moving_left = False
        self.protected_until = 0
        self.shield = self._create_shield()

    def _create_shield(self) -> pygame.Surface:
        """Outline the ship by drawing its silhouette behind it."""
        mask = pygame.mask.from_surface(self.image)
        silhouette = mask.to_surface(setcolor=self.settings.shield_color,
                                     unsetcolor=(0, 0, 0, 0))
        shield = pygame.Surface(self.rect.inflate(4, 4).size, pygame.SRCALPHA)
        for offset in ((0, 2), (4, 2), (2, 0), (2, 4)):
            shield.blit(silhouette, offset)
        return shield

    def _center_ship(self) -> None:
        """Center the ship above the bottom edge and reset its float position."""
        self.rect.midbottom = (
            self.boundaries.centerx,
            self.boundaries.bottom - self.settings.ship_bottom_margin)
        self.x = float(self.rect.x)

    def update(self, dt: float) -> None:
        """Move the ship and its shots."""
        self._update_ship_movement(dt)
        self.arsenal.update_arsenal(dt)

    def _update_ship_movement(self, dt: float) -> None:
        """Update the ship's position based on the movement flags."""
        if self.moving_right:
            self.x += self.settings.ship_speed * dt
        if self.moving_left:
            self.x -= self.settings.ship_speed * dt
        self.x = max(0, min(self.x, self.boundaries.width - self.rect.width))
        self.rect.x = round(self.x)

    def fire(self) -> bool:
        """Fire a bullet through the arsenal."""
        return self.arsenal.fire_bullet()

    def check_collisions(self, other_group, dokill: bool = False) -> bool:
        """Return whether an unprotected ship collides with another sprite."""
        if pygame.time.get_ticks() < self.protected_until:
            return False
        hit = pygame.sprite.spritecollideany(self, other_group)
        if hit is None:
            return False
        if self.game.game_stats.ships_left > 1:
            self.game.explode(self.rect.clip(hit.rect).center)
        if dokill:
            hit.kill()
        return True

    def protect(self) -> None:
        """Give the ship a brief protection period after losing a life."""
        self.protected_until = (
            pygame.time.get_ticks() + self.settings.ship_protection_duration)

    def draw(self) -> None:
        """Draw the ship and its shield while protected."""
        self.arsenal.draw()
        if not self.game.game_stats.ships_left:
            return
        if pygame.time.get_ticks() < self.protected_until:
            self.screen.blit(self.shield, self.rect.move(-2, -2))
        self.screen.blit(self.image, self.rect)
