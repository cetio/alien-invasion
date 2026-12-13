"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Buttons for the game's menus.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-13
"""
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class Button:
    """A centered button with a rendered label."""

    def __init__(self, game: "AlienInvasion", message: str) -> None:
        """Create the button and prepare its label."""
        self.screen = game.screen
        self.settings = game.settings

        font_path = str(self.settings.font_file)
        self.font = pygame.font.Font(font_path, self.settings.button_font_size)

        size = (self.settings.button_w, self.settings.button_h)
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = self.screen.get_rect().center

        color = self.settings.text_color
        self.message_image = self.font.render(message, True, color)
        self.message_rect = self.message_image.get_rect(center=self.rect.center)

    def draw(self) -> None:
        """Draw the button background, border, and centered label."""
        self.screen.fill(self.settings.button_color, self.rect)
        border = self.settings.button_border_color
        pygame.draw.rect(self.screen, border, self.rect, width=2)
        self.screen.blit(self.message_image, self.message_rect)

    def check_clicked(self, mouse_position: tuple[int, int]) -> bool:
        """Return whether the mouse click landed inside the button."""
        return self.rect.collidepoint(mouse_position)
