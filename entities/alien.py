"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The alien enemies.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
from pathlib import Path
from typing import TYPE_CHECKING

import pygame
from pygame.sprite import Sprite

from entity import Entity

if TYPE_CHECKING:
    from entities.alien_fleet import AlienFleet


class Alien(Sprite, Entity):
    """Alien enemy entity class."""

    def __init__(
        self,
        fleet: "AlienFleet",
        x: int,
        y: int,
        image_file: Path,
        hp: int,
    ) -> None:
        """Create an alien at the given position."""
        super().__init__()

        self.fleet = fleet
        self.game = fleet.game
        self.settings = self.game.settings
        self.screen = self.game.screen
        self.layer = 3
        self.priority = 3
        self.boundaries = self.game.screen.get_rect()

        size = (self.settings.alien_w, self.settings.alien_h)
        image = pygame.image.load(image_file)
        self.image = pygame.transform.scale(image, size)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.x = float(x)
        self.hp = hp


class ShieldAlien(Alien):
    """Armored alien that marches with the fleet."""

    def __init__(self, fleet: "AlienFleet", x: int, y: int) -> None:
        # TODO: Add an HP bar.
        super().__init__(fleet, x, y, fleet.settings.shield_alien_file, 2)
        self.right_image = self.image
        self.left_image = pygame.transform.flip(self.image, True, False)

    def update(self, dt: float) -> None:
        """March with the fleet or retreat to the nearest side."""
        direction = self.fleet.fleet_direction
        speed = self.settings.fleet_speed
        retreating = not self.fleet.spitfires
        if retreating:
            speed *= self.settings.retreat_speed_multiplier
            if self.rect.centerx != self.boundaries.centerx:
                direction = -1 if self.rect.centerx < self.boundaries.centerx else 1

        self.x += speed * direction * dt
        self.rect.x = round(self.x)
        self.image = self.right_image if direction > 0 else self.left_image

        if retreating and not self.boundaries.colliderect(self.rect):
            self.kill()

    def check_edges(self) -> bool:
        """Check the edge we're moving toward."""
        if self.fleet.fleet_direction > 0:
            return self.rect.right >= self.boundaries.right
        return self.rect.left <= self.boundaries.left


class SpitfireAlien(Alien):
    """Ranged alien in the back row."""

    def __init__(self, fleet: "AlienFleet", x: int, y: int) -> None:
        super().__init__(fleet, x, y, fleet.settings.spitfire_alien_file, 1)
        self.paused_until = 0
        self.target_x = self.rect.centerx
        self.speed = self.settings.spitfire_speed

    def take_cover(self, columns: set[int]) -> None:
        """Reserve the nearest available shield column."""
        center = self.rect.centerx
        self.target_x = center
        self.speed = self.settings.spitfire_speed

        if not columns:
            return

        self.target_x = min(columns, key=lambda x: abs(x - center))
        columns.remove(self.target_x)

        if abs(self.target_x - center) > self.rect.width // 2:
            self.speed = self.settings.peek_speed

    def aim(self, ship_x: int) -> None:
        self.target_x = ship_x
        self.speed = self.settings.peek_speed

    def update(self, dt: float) -> None:
        """Move toward cover or line up a shot."""
        if pygame.time.get_ticks() < self.paused_until:
            return

        step = self.speed * dt
        center = self.x + self.rect.width // 2
        distance = self.target_x - center

        self.x += max(-step, min(step, distance))
        self.rect.x = round(self.x)
