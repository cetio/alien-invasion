"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The alien enemies.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
from typing import TYPE_CHECKING

import pygame
from pygame.sprite import Sprite

from entity import Entity

if TYPE_CHECKING:
    from entities.alien_fleet import AlienFleet


class Alien(Sprite, Entity):
    """Alien enemy entity class."""

    def __init__(self, fleet: "AlienFleet", x, y, image_file, hp: int) -> None:
        """Create an alien at the given position."""
        super().__init__()

        self.fleet = fleet
        self.game = fleet.game
        self.settings = self.game.settings
        self.screen = self.game.screen
        self.layer = 3
        self.priority = 3
        self.boundaries = self.game.screen.get_rect()

        self.image = pygame.image.load(image_file)
        self.image = pygame.transform.scale(
            self.image, (self.settings.alien_w, self.settings.alien_h))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.x = float(x)
        self.hp = hp

    def draw(self) -> None:
        """Draw the alien at its current position."""
        self.screen.blit(self.image, self.rect)


class ShieldAlien(Alien):
    """Armored alien that marches with the fleet."""

    def __init__(self, fleet: "AlienFleet", x, y) -> None:
        # TODO: Add an HP bar.
        super().__init__(fleet, x, y, fleet.settings.shield_alien_file, 2)
        self.right_image = self.image
        self.left_image = pygame.transform.flip(self.image, True, False)

    def update(self, dt: float) -> None:
        """March in the fleet's current direction."""
        direction = self.fleet.fleet_direction
        self.x += self.settings.fleet_speed * direction * dt
        self.rect.x = round(self.x)
        self.image = self.right_image if direction > 0 else self.left_image

    def check_edges(self) -> bool:
        """Check the edge we're moving toward."""
        if self.fleet.fleet_direction > 0:
            return self.rect.right >= self.boundaries.right
        return self.rect.left <= self.boundaries.left


class SpitfireAlien(Alien):
    """Ranged alien in the back row."""

    def __init__(self, fleet: "AlienFleet", x, y) -> None:
        super().__init__(fleet, x, y, fleet.settings.spitfire_alien_file, 1)
        self.paused_until = 0
        self.target_x = self.rect.centerx
        self.speed = self.settings.spitfire_speed

    def update(self, dt: float) -> None:
        """Move toward cover or line up a shot."""
        if pygame.time.get_ticks() < self.paused_until:
            return
        step = self.speed * dt
        distance = self.target_x - self.rect.width // 2 - self.x
        self.x += max(-step, min(step, distance))
        self.rect.x = round(self.x)
