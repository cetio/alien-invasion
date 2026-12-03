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
        self.hit_spark_frames = self._load_hit_spark_frames()
        self.hit_spark_fps = self.settings.hit_spark_fps
        self.hit_spark_duration = (
            len(self.hit_spark_frames) * 1000 // self.hit_spark_fps)
        self.hit_sparks: list[tuple[tuple[int, int], int]] = []

    def _load_hit_spark_frames(self) -> list[pygame.Surface]:
        """Slice the horizontal hit-spark sprite sheet into square frames."""
        sheet = pygame.image.load(self.settings.hit_spark_file)
        frame_size = sheet.get_height()
        frame_count = sheet.get_width() // frame_size
        frames = []
        for index in range(frame_count):
            frame = pygame.Surface((frame_size, frame_size), pygame.SRCALPHA)
            frame.blit(sheet, (0, 0),
                       pygame.Rect(index * frame_size, 0, frame_size, frame_size))
            frames.append(frame)
        return frames

    def _center_ship(self) -> None:
        """Center the ship above the bottom edge and reset its float position."""
        self.rect.midbottom = (
            self.boundaries.centerx,
            self.boundaries.bottom - self.settings.ship_bottom_margin)
        self.x = float(self.rect.x)

    def update(self) -> None:
        """Update the ship's position, hit sparks, and arsenal."""
        now = pygame.time.get_ticks()
        self.hit_sparks = [
            (offset, started_at) for offset, started_at in self.hit_sparks
            if 0 <= now - started_at < self.hit_spark_duration
        ]
        self._update_ship_movement()
        self.arsenal.update_arsenal()

    def _update_ship_movement(self) -> None:
        """Update the ship's position based on the movement flags."""
        if self.moving_right and self.rect.right < self.boundaries.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > self.boundaries.left:
            self.x -= self.settings.ship_speed
        self.rect.x = self.x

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
        self._spawn_hit_spark(hit)
        if dokill:
            hit.kill()
        return True

    def _spawn_hit_spark(self, hit: pygame.sprite.Sprite) -> None:
        """Record a one-shot hit spark anchored to the ship at the impact point."""
        overlap = self.rect.clip(hit.rect)
        contact = overlap.center if overlap.size != (0, 0) else self.rect.center
        offset = (contact[0] - self.rect.centerx, contact[1] - self.rect.centery)
        self.hit_sparks.append((offset, pygame.time.get_ticks()))

    def protect(self) -> None:
        """Give the ship a brief protection period after losing a life."""
        self.protected_until = (
            pygame.time.get_ticks() + self.settings.ship_protection_duration)

    def draw(self) -> None:
        """Draw the arsenal, blink the ship while protected, and draw hit sparks."""
        self.arsenal.draw()
        now = pygame.time.get_ticks()
        remaining = self.protected_until - now
        # TODO: Shield sprite
        if remaining <= 0 or (remaining // 100) % 2 == 0:
            self.screen.blit(self.image, self.rect)
        self._draw_hit_sparks(now)

    def _draw_hit_sparks(self, now: int) -> None:
        """Draw any active hit-spark frames over the ship."""
        for offset, started_at in self.hit_sparks:
            elapsed = now - started_at
            if elapsed < 0 or elapsed >= self.hit_spark_duration:
                continue
            frame_index = min(
                len(self.hit_spark_frames) - 1,
                elapsed * self.hit_spark_fps // 1000,
            )
            frame = self.hit_spark_frames[frame_index]
            spark_rect = frame.get_rect(center=(
                self.rect.centerx + offset[0],
                self.rect.centery + offset[1],
            ))
            self.screen.blit(frame, spark_rect)
