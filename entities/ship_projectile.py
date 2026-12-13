"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The player ship's projectiles.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-03
"""
from typing import TYPE_CHECKING

from projectile import ProjectileEntity

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class ShipProjectile(ProjectileEntity):
    """Animated laser projectile fired by the player's ship."""

    def __init__(self, game: "AlienInvasion") -> None:
        """Create a projectile above the ship's current position."""
        settings = game.settings
        color = game.arsenal.heat_color()

        super().__init__(
            game=game,
            sheet_path=settings.bullet_file,
            frame_count=settings.bullet_frames,
            size=(settings.bullet_w, settings.bullet_h),
            frame_duration_ms=settings.laser_frame_ms,
            velocity_y=-settings.bullet_speed,
            anchor_midtop=game.ship.rect.midtop,
            tint=color if color != settings.laser_color else None,
        )
