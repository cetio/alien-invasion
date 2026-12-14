"""Program Name: Alien Invasion - Track 2
Author: cet
Purpose: Tests for button clicks.
Starter Code Links: https://github.com/cetio/alien-invasion/tree/main
Date Updated: 2026-12-13
"""
import unittest
from types import SimpleNamespace

import pygame

from button import Button
from settings import Settings


class ButtonTests(unittest.TestCase):
    """Unit tests for the centered menu Button."""

    def test_click_play(self) -> None:
        """Verify hit testing accepts center clicks and rejects misses."""
        pygame.font.init()
        self.addCleanup(pygame.font.quit)

        screen = pygame.Surface((1200, 800))
        game = SimpleNamespace(screen=screen, settings=Settings())
        button = Button(game, "Play")

        self.assertTrue(button.check_clicked(screen.get_rect().center))
        self.assertFalse(button.check_clicked((0, 0)))


if __name__ == '__main__':
    unittest.main()
