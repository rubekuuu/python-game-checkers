import pygame
import sys
from constants import *
from game import Game
from menu import Menu

class CheckersApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Checkers Game - By: rubekuuu")
        self.clock = pygame.time.Clock()
        self.game = Game(self.screen)
        self.menu = Menu(self.screen)
        self.state = "menu"  # Can be "menu", "game", or "game_over"
        self.winner = None

    def run(self):
        while True:
            if self.state == "menu":
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.menu.start_button.collidepoint(event.pos):
                            self.state = "game"
                            self.game = Game(self.screen)  # Reset game

                self.menu.draw()

            elif self.state == "game":
                winner = self.game.run()
                if winner:
                    self.winner = winner
                    self.state = "game_over"

            elif self.state == "game_over":
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        mouse_pos = pygame.mouse.get_pos()
                        if self.menu.restart_button.collidepoint(mouse_pos):
                            self.state = "game"
                            self.game = Game(self.screen)
                        elif self.menu.menu_button.collidepoint(mouse_pos):
                            self.state = "menu"

                self.menu.draw_game_over(self.winner)

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    app = CheckersApp()
    app.run()