"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The alien fleet's projectiles.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-03
"""
from typing import TYPE_CHECKING

from projectile import ProjectileEntity

if TYPE_CHECKING:
    from entities.alien import Alien


class AlienProjectile(ProjectileEntity):
    """Animated monochrome laser projectile fired by an alien."""

    def __init__(self, alien: "Alien") -> None:
        """Create a projectile below the firing alien."""
        settings = alien.game.settings

        super().__init__(
            game=alien.game,
            sheet_path=settings.alien_bullet_file,
            frame_count=settings.alien_bullet_frames,
            size=(settings.alien_bullet_w, settings.alien_bullet_h),
            frame_duration_ms=settings.laser_frame_ms,
            velocity_y=settings.alien_bullet_speed,
            anchor_midtop=alien.rect.midbottom,
        )
