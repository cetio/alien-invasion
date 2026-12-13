"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Interface and base classes for game entities.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-03
"""
from abc import ABC, abstractmethod
from functools import cache
from pathlib import Path

import pygame
from pygame.sprite import Sprite


class Entity(ABC):
    """Base class for all game entities for tick and draw cycles."""

    layer: int
    priority: int

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update the entity's state for this frame."""

    @abstractmethod
    def draw(self) -> None:
        """Draw the entity to the screen."""


class SpriteSheetEntity(Sprite, Entity):
    """Base entity animated from a horizontal sprite-sheet strip."""

    def __init__(
        self,
        screen: pygame.Surface,
        sheet_path: Path,
        frame_count: int | None = None,
        size: tuple[int, int] | None = None,
        frame_duration_ms: int = 80,
        layer: int = 1,
        priority: int = 1,
        tint: tuple[int, int, int] | None = None,
    ) -> None:
        """Load sprite-sheet frames and initialize animation state."""
        super().__init__()

        self.screen = screen
        self.layer = layer
        self.priority = priority

        self.frames = self.load_frames(sheet_path, frame_count, size, tint)
        self.frame_duration_ms = frame_duration_ms
        self.animation_started_at = pygame.time.get_ticks()

        self.image = self.frames[0]
        self.rect = self.image.get_rect()

    @staticmethod
    @cache
    def load_frames(
        sheet_path: Path,
        frame_count: int | None = None,
        size: tuple[int, int] | None = None,
        tint: tuple[int, int, int] | None = None,
    ) -> list[pygame.Surface]:
        """Slice a horizontal sprite sheet into equally sized frames."""
        sheet = pygame.image.load(sheet_path)
        if tint is not None:
            SpriteSheetEntity._tint_sheet(sheet, tint)

        width, height = sheet.get_size()
        count = frame_count or width // height
        frame_width = width // count

        frames = []
        for index in range(count):
            area = pygame.Rect(index * frame_width, 0, frame_width, height)
            frame = sheet.subsurface(area).copy()
            if size is not None:
                frame = pygame.transform.scale(frame, size)

            frames.append(frame)

        return frames

    @staticmethod
    def _tint_sheet(sheet: pygame.Surface, color: tuple[int, int, int]) -> None:
        """Change the hue while preserving highlights and shadows."""
        hue = pygame.Color(*color).hsva[0]
        for x in range(sheet.get_width()):
            for y in range(sheet.get_height()):
                pixel = sheet.get_at((x, y))
                if not pixel.a:
                    continue

                _, saturation, value, alpha = pixel.hsva
                pixel.hsva = hue, saturation, value, alpha
                sheet.set_at((x, y), pixel)

    def update(self, dt: float) -> None:
        """Advance the active sprite-sheet frame based on elapsed time."""
        elapsed = max(0, pygame.time.get_ticks() - self.animation_started_at)
        frame_index = (elapsed // self.frame_duration_ms) % len(self.frames)
        self.image = self.frames[frame_index]

    def draw(self) -> None:
        """Draw the current frame at the entity's position."""
        self.screen.blit(self.image, self.rect)
