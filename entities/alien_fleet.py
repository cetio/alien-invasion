"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: The alien fleet.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
from typing import TYPE_CHECKING

import pygame

from entities.alien import Alien, ShieldAlien, SpitfireAlien
from entities.alien_arsenal import AlienArsenal
from entity import Entity

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class AlienFleet(Entity):
    """Manages the fleet's aliens and layout."""

    def __init__(self, game: "AlienInvasion") -> None:
        """Create an empty fleet."""
        self.game = game
        self.settings = game.settings
        self.layer = 3
        self.priority = 3
        self.fleet = pygame.sprite.Group()
        self.shields = pygame.sprite.Group()
        self.spitfires = pygame.sprite.Group()
        self.arsenal = AlienArsenal(self)
        self.fleet_direction = self.settings.fleet_direction
        self.drop_speed = self.settings.fleet_drop_speed

    def create_fleet(self) -> None:
        """Place the spitfires behind two rows of shields."""
        self.fleet.empty()
        self.shields.empty()
        self.spitfires.empty()
        self.arsenal.reset()

        spacing = 2 * self.settings.alien_w
        columns = max(1, self.settings.screen_w // spacing - 1)
        fleet_width = (columns - 1) * spacing + self.settings.alien_w
        start = (self.settings.screen_w - fleet_width) // 2
        positions = range(start, start + columns * spacing, spacing)

        self._create_shields(positions)
        self._create_spitfires(positions)
        self.fleet.add(self.shields, self.spitfires)

    def _create_shields(self, positions: range) -> None:
        """Stagger the shield rows into a shallow chevron."""
        height = self.settings.alien_h
        depth = height // 2
        row_spacing = 2 * height - depth // 2
        middle = len(positions) // 2

        for column, x in enumerate(positions):
            distance = abs(column - middle)
            stagger = depth * (middle - distance) // max(1, middle)

            for row in (1, 2):
                y = height + row * row_spacing + stagger
                self.shields.add(ShieldAlien(self, x, y))

    def _create_spitfires(self, positions: range) -> None:
        """Space the back row evenly across the shield columns."""
        count = max(1, round(len(positions) / 3))
        last_column = len(positions) - 1
        gaps = max(1, count - 1)

        for index in range(count):
            column = round(index * last_column / gaps)
            x = positions[column]
            self.spitfires.add(SpitfireAlien(self, x, self.settings.alien_h))

    def update(self, dt: float) -> None:
        """Move the fleet and update its arsenal."""
        self._check_fleet_edges()
        self.shields.update(dt)
        self.arsenal.update_arsenal(dt)
        if self.spitfires:
            self._update_spitfires(dt)

    def _update_spitfires(self, dt: float) -> None:
        """Keep the back row in cover until the nearest spitfire takes aim."""
        row = self.spitfires.sprites()
        ship_x = self.game.ship.rect.centerx
        shooter = min(row, key=lambda alien: abs(alien.rect.centerx - ship_x))
        columns = {shield.rect.centerx for shield in self.shields}
        elapsed = pygame.time.get_ticks() - self.arsenal.last_fire
        half = self.settings.alien_w // 2
        covered = any(abs(x - ship_x) <= half for x in columns)
        peek_at = self.settings.alien_fire_interval - self.settings.peek_duration
        aiming = not columns or (not covered and elapsed >= peek_at)

        for index, alien in enumerate(row):
            target = alien.rect.centerx
            alien.speed = self.settings.spitfire_speed
            if alien == shooter and aiming:
                target = ship_x
                alien.speed = self.settings.peek_speed
            elif columns:
                target = min(columns, key=lambda x: abs(x - alien.rect.centerx))
                columns.remove(target)
                if abs(target - alien.rect.centerx) > half:
                    alien.speed = self.settings.peek_speed

            # Leave room for the neighboring spitfires.
            left = row[index - 1].rect.right if index else 0
            right = self.settings.screen_w
            if index + 1 < len(row):
                right = row[index + 1].rect.left
            alien.target_x = max(left + half, min(target, right - half))
            alien.update(dt)

        aligned = abs(shooter.rect.centerx - ship_x) <= 8
        if covered or aligned or elapsed >= self.settings.alien_fire_interval * 2:
            self.arsenal.fire_bullet(shooter)

    def _check_fleet_edges(self) -> None:
        """Drop and reverse the shields when they reach an edge."""
        for alien in self.shields:
            if alien.check_edges():
                self.fleet_direction *= -1
                for shield in self.shields:
                    shield.rect.y += self.drop_speed
                break

    def check_collisions(self, other_group) -> int:
        """Damage each alien hit and count the kills."""
        hits = pygame.sprite.groupcollide(self.fleet, other_group, False, True)
        destroyed = 0
        for alien, bullets in hits.items():
            alien.hp -= len(bullets)
            if alien.hp <= 0:
                alien.kill()
                destroyed += 1
                self.game.explode(alien.rect.center)
            else:
                self.game.explode(alien.rect.clip(bullets[0].rect).center)
        if hits:
            self.game.impact_sound.play()
        return destroyed

    def check_fleet_bottom(self) -> bool:
        """Return whether any alien has reached the bottom of the screen."""
        for alien in self.shields:
            if alien.rect.bottom >= self.settings.screen_h:
                return True
        return False

    def check_destroyed_status(self) -> bool:
        """Return whether no aliens remain in the fleet."""
        return not self.fleet

    def draw(self) -> None:
        """Draw the arsenal and surviving aliens."""
        self.arsenal.draw()
        alien: Alien
        for alien in self.fleet:
            alien.draw()
