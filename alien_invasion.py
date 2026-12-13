#!/usr/bin/env python3.12
"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Alien Invasion - main game module.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-11-15
"""
import argparse
import sys

import pygame

from button import Button
from entities.alien_fleet import AlienFleet
from entities.ship_arsenal import ShipArsenal
from entities.ship import Ship
from game_stats import GameStats
from hud import HUD
from settings import Settings


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self, milestone: str = "final") -> None:
        """Initialize the game, and create game resources."""
        pygame.init()

        self.milestone = milestone
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.game_stats = GameStats(self)

        self.screen = pygame.display.set_mode(
            (self.settings.screen_w, self.settings.screen_h))
        pygame.display.set_caption(self.settings.name)
        if self.milestone == "final":
            self.play_button = Button(self, "Play")
            self.hud = HUD(self)

        self.bg = pygame.image.load(self.settings.bg_file)
        self.bg = pygame.transform.scale(
            self.bg, (self.settings.screen_w, self.settings.screen_h))

        self.arsenal = ShipArsenal(self)
        self.ship = Ship(self, self.arsenal)
        self.entities = [self.ship]
        self.explosions = []
        if self.milestone != "1":
            self.alien_fleet = AlienFleet(self)
            self.alien_fleet.create_fleet()
            self.entities.append(self.alien_fleet)

        pygame.mixer.init()
        self.laser_sound = pygame.mixer.Sound(self.settings.laser_sound)
        self.laser_sound.set_volume(0.7)
        self.impact_sound = pygame.mixer.Sound(self.settings.impact_sound)
        self.impact_sound.set_volume(0.7)

        if self.milestone == "final":
            self.button_sound = pygame.mixer.Sound(self.settings.button_sound)
            self.button_sound.set_volume(0.5)
            pygame.mixer.music.set_volume(0.4)

        self.running = True
        self.menu_visible_at = 0
        self.active = self.milestone != "final"
        pygame.mouse.set_visible(not self.active)

    def run_game(self) -> None:
        """Start the main loop for the game."""
        while self.running:
            dt = min(self.clock.tick(self.settings.fps) / 1000, 0.05)
            self._check_input()
            if self.active:
                self._update_entities(dt)
                if self.milestone != "1":
                    self._check_collisions()
            self._update_screen()

    def _update_entities(self, dt: float) -> None:
        """Update each entity in priority order."""
        for entity in sorted(self.entities, key=lambda entity: entity.priority):
            entity.update(dt)

    def _check_collisions(self) -> None:
        """Check ship, bottom-edge, and projectile collisions."""
        if self.ship.check_collisions(self.alien_fleet.fleet):
            self._check_game_status()
            return
        if self.ship.check_collisions(self.alien_fleet.arsenal.arsenal,
                                      dokill=True):
            self._check_game_status(reset_level=False)
            return
        if self.alien_fleet.check_fleet_bottom():
            self._check_game_status()
            return
        destroyed = self.alien_fleet.check_collisions(self.arsenal.arsenal)
        if destroyed:
            if self.milestone == "final":
                self.game_stats.update(destroyed)
                self.hud.update_scores()
            if self.alien_fleet.check_destroyed_status():
                self.game_stats.update_level()
                if self.milestone == "final":
                    self.hud.update_level()
                self.settings.increase_difficulty()
                self._reset_level()

    def _restart_game(self) -> None:
        """Restore gameplay defaults and reset the world for a new run."""
        self.settings.initialize_dynamic_settings()
        self.game_stats.reset_stats()
        if self.milestone == "final":
            self.hud.update_scores()
            self.hud.update_level()
        self.ship.moving_right = False
        self.ship.moving_left = False
        self.ship.protected_until = 0
        self.explosions.clear()
        if self.milestone != "1":
            self.alien_fleet.fleet_direction = self.settings.fleet_direction
            self.alien_fleet.drop_speed = self.settings.fleet_drop_speed
        self._reset_level()
        self.active = True
        if self.milestone == "final":
            pygame.mixer.music.load(self.settings.background_music)
            pygame.mixer.music.play(loops=-1)
        pygame.mouse.set_visible(False)

    def _reset_level(self) -> None:
        """Clear projectiles, rebuild the fleet, and re-center the ship."""
        self.ship.arsenal.arsenal.empty()
        if self.milestone != "1":
            self.alien_fleet.create_fleet()
        self.ship._center_ship()

    def _check_game_status(self, reset_level=True) -> None:
        """Spend a ship and protect survivors, resetting the fleet if needed."""
        self.impact_sound.play()
        self.game_stats.ships_left -= 1
        if self.game_stats.ships_left > 0:
            if reset_level:
                self._reset_level()
            self.ship.protect()
        else:
            self.active = False
            if self.milestone == "final":
                self.explode(self.ship.rect.center)
                self.menu_visible_at = pygame.time.get_ticks() + self.settings.game_over_delay
                pygame.mixer.music.load(self.settings.endgame_music)
                pygame.mixer.music.play(loops=-1)
            else:
                self._restart_game()

    def explode(self, center: tuple[int, int]) -> None:
        """Start an explosion at the point of impact."""
        self.explosions.append((center, pygame.time.get_ticks()))

    def _draw_explosions(self) -> None:
        """Draw eight sparks moving away from each hit."""
        now = pygame.time.get_ticks()
        for center, start in self.explosions.copy():
            elapsed = now - start
            if elapsed >= self.settings.burst_duration:
                self.explosions.remove((center, start))
                continue

            x, y = center
            distance = 4 + elapsed // 12
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1),
                           (0, -1), (0, 1), (-1, 0), (1, 0)):
                pygame.draw.rect(self.screen, self.settings.burst_color,
                                 (x + dx * distance, y + dy * distance, 4, 4))

    def _update_screen(self) -> None:
        """Draw the background and entities in layer order, then flip."""
        # Background is always layer 0 and other entities can't be below or equal to it.
        self.screen.blit(self.bg, (0, 0))

        for entity in sorted(self.entities, key=lambda entity: entity.layer):
            entity.draw()
        self._draw_explosions()

        if self.milestone == "final" and self.active:
            self.hud.draw()
        elif self._menu_visible():
            self.hud.draw()
            self.play_button.draw()
            pygame.mouse.set_visible(True)

        pygame.display.flip()

    def _check_input(self) -> None:
        """Respond to keyboard, mouse, and window events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit_game()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self._check_button_clicked(event.pos)

    def _quit_game(self) -> None:
        """Save score records and close the game."""
        self.running = False
        if self.milestone == "final":
            self.game_stats.save_scores()
        pygame.quit()
        sys.exit()

    def _menu_visible(self) -> bool:
        """Wait for the ship to explode before allowing a restart."""
        return (self.milestone == "final" and not self.active
                and pygame.time.get_ticks() >= self.menu_visible_at)

    def _check_button_clicked(self, mouse_position) -> None:
        """Start a new run when the inactive Play button is clicked."""
        if self._menu_visible() and self.play_button.check_clicked(mouse_position):
            self.button_sound.play()
            self._restart_game()

    def _check_keydown_events(self, event: pygame.event.Event) -> None:
        """Respond to keypresses."""
        if event.key == pygame.K_RIGHT and self.active:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT and self.active:
            self.ship.moving_left = True
        elif event.key == pygame.K_SPACE:
            if self.active and self.ship.fire():
                self.laser_sound.play()
            elif self._menu_visible():
                self.button_sound.play()
                self._restart_game()
        elif event.key == pygame.K_q:
            self._quit_game()

    def _check_keyup_events(self, event: pygame.event.Event) -> None:
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Alien Invasion - Track 2")
    parser.add_argument("--milestone", choices=("1", "2", "final"),
                        default="final", help="Choose the submission scope")
    arguments = parser.parse_args()
    window = AlienInvasion(arguments.milestone)
    window.run_game()
