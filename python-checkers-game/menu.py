import pygame
from constants import *

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        # Create buttons
        button_width = 200
        button_height = 60
        
        # Center the buttons
        start_x = WIDTH // 2 - button_width // 2
        start_y = HEIGHT // 2
        
        self.start_button = pygame.Rect(start_x, start_y, button_width, button_height)
        self.restart_button = pygame.Rect(start_x, start_y, button_width, button_height)
        self.menu_button = pygame.Rect(start_x, start_y + button_height + 20, button_width, button_height)
        
        # Animation variables
        self.title_offset = 0
        self.title_direction = 1
        self.animation_speed = 0.5

    def draw_button(self, button, text, hover_color=GOLD):
        mouse_pos = pygame.mouse.get_pos()
        color = GOLD if button.collidepoint(mouse_pos) else BROWN
        
        # Draw button with a slight 3D effect
        pygame.draw.rect(self.screen, color, button)
        pygame.draw.rect(self.screen, (color[0] * 0.8, color[1] * 0.8, color[2] * 0.8),
                        button, 2)
        
        # Draw text
        text_surface = self.font_medium.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=button.center)
        self.screen.blit(text_surface, text_rect)

    def draw(self):
        # Fill background with a gradient
        for i in range(HEIGHT):
            color = (
                int(CREAM[0] * (1 - i/HEIGHT) + BROWN[0] * (i/HEIGHT)),
                int(CREAM[1] * (1 - i/HEIGHT) + BROWN[1] * (i/HEIGHT)),
                int(CREAM[2] * (1 - i/HEIGHT) + BROWN[2] * (i/HEIGHT))
            )
            pygame.draw.line(self.screen, color, (0, i), (WIDTH, i))

        # Animate title
        self.title_offset += self.animation_speed * self.title_direction
        if abs(self.title_offset) > 10:
            self.title_direction *= -1

        # Draw title with animation
        title = self.font_large.render("Checkers Game", True, GOLD)
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//3 + self.title_offset))
        self.screen.blit(title, title_rect)

        # Draw creator name
        creator = self.font_small.render("Created by: Rodrigo Victor Beltran", True, BLACK)
        creator_rect = creator.get_rect(center=(WIDTH//2, HEIGHT - 50))
        self.screen.blit(creator, creator_rect)

        # Draw start button
        self.draw_button(self.start_button, "Start Game")

    def draw_game_over(self, winner):
        # Fill background
        self.screen.fill(CREAM)

        # Draw winner text with animation
        self.title_offset += self.animation_speed * self.title_direction
        if abs(self.title_offset) > 10:
            self.title_direction *= -1

        winner_text = self.font_large.render(f"{winner} Wins!", True, GOLD)
        text_rect = winner_text.get_rect(center=(WIDTH//2, HEIGHT//3 + self.title_offset))
        self.screen.blit(winner_text, text_rect)

        # Draw buttons
        self.draw_button(self.restart_button, "Play Again")
        self.draw_button(self.menu_button, "Main Menu")