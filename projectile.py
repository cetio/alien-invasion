"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Base class for sprite-sheet projectile entities.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-03
"""
from pathlib import Path
from typing import TYPE_CHECKING

from entity import SpriteSheetEntity

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class ProjectileEntity(SpriteSheetEntity):
    """Base projectile entity animated from a sprite sheet and moving vertically."""

    def __init__(
        self,
        game: "AlienInvasion",
        sheet_path: Path,
        frame_count: int,
        size: tuple[int, int],
        frame_duration_ms: int,
        velocity_y: float,
        anchor_midtop: tuple[int, int],
        tint: tuple[int, int, int] | None = None,
    ) -> None:
        """Initialize the animated projectile at its spawn position."""
        self.game = game
        self.settings = game.settings

        super().__init__(
            screen=game.screen,
            sheet_path=sheet_path,
            frame_count=frame_count,
            size=size,
            frame_duration_ms=frame_duration_ms,
            layer=2,
            priority=2,
            tint=tint,
        )

        self.velocity_y = velocity_y
        self.rect.midtop = anchor_midtop
        self.y = float(self.rect.y)

    def update(self, dt: float) -> None:
        """Move the projectile vertically and advance its sprite-sheet frame."""
        self.y += self.velocity_y * dt
        self.rect.y = round(self.y)

        super().update(dt)
