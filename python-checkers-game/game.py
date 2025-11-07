import pygame
import math
import sys
from constants import *

class Piece:
    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        self.x = 0
        self.y = 0
        self.calc_pos()
        self.target_x = self.x
        self.target_y = self.y
        self.moving = False
        self.crown_offset = 0
        self.crown_direction = 1
        
    def calc_pos(self):
        self.x = SQUARE_SIZE * self.col + SQUARE_SIZE // 2
        self.y = SQUARE_SIZE * self.row + SQUARE_SIZE // 2
        
    def make_king(self):
        self.king = True
        
    def draw(self, screen):
        radius = SQUARE_SIZE//2 - 15
        
        # Draw larger shadow
        shadow_radius = radius + 2
        pygame.draw.circle(screen, (30, 30, 30), (self.x + 5, self.y + 5), shadow_radius)
        
        # Draw main piece with border
        border_color = (70, 70, 70) if self.color == WHITE else (20, 20, 20)
        pygame.draw.circle(screen, border_color, (self.x, self.y), radius + 1)
        pygame.draw.circle(screen, self.color, (self.x, self.y), radius)
        
        # Draw inner shadow for depth
        inner_shadow = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        if self.color == WHITE:
            pygame.draw.circle(inner_shadow, (0, 0, 0, 30), (radius, radius), radius)
        else:
            pygame.draw.circle(inner_shadow, (0, 0, 0, 40), (radius, radius), radius)
        screen.blit(inner_shadow, (self.x - radius, self.y - radius))
        
        # Draw highlight for 3D effect
        highlight = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        highlight_color = (255, 255, 255, 70) if self.color == WHITE else (255, 255, 255, 40)
        pygame.draw.circle(highlight, highlight_color, (radius, radius-2), radius-4)
        screen.blit(highlight, (self.x - radius, self.y - radius))
        
        if self.king:
            # Animate crown
            self.crown_offset += 0.2 * self.crown_direction
            if abs(self.crown_offset) > 3:
                self.crown_direction *= -1
                
            # Draw crown
            crown_radius = radius // 2
            crown_y = self.y - crown_radius + self.crown_offset
            
            # Crown points
            points = [
                (self.x - crown_radius, crown_y + crown_radius),
                (self.x - crown_radius//2, crown_y),
                (self.x, crown_y + crown_radius//2),
                (self.x + crown_radius//2, crown_y),
                (self.x + crown_radius, crown_y + crown_radius)
            ]
            
            pygame.draw.polygon(screen, GOLD, points)
            
    def move(self, row, col):
        self.row = row
        self.col = col
        self.target_x = SQUARE_SIZE * col + SQUARE_SIZE // 2
        self.target_y = SQUARE_SIZE * row + SQUARE_SIZE // 2
        self.moving = True
        
    def update(self):
        if self.moving:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            
            if abs(dx) < PIECE_MOVE_SPEED and abs(dy) < PIECE_MOVE_SPEED:
                self.x = self.target_x
                self.y = self.target_y
                self.moving = False
            else:
                self.x += math.copysign(PIECE_MOVE_SPEED, dx)
                self.y += math.copysign(PIECE_MOVE_SPEED, dy)

class Board:
    def __init__(self):
        self.board = []
        self.selected_piece = None
        self.red_left = self.white_left = 12
        self.red_kings = self.white_kings = 0
        self.create_board()
        
    def draw_squares(self, screen):
        screen.fill(CREAM)
        for row in range(ROWS):
            for col in range(row % 2, ROWS, 2):
                pygame.draw.rect(screen, BROWN,
                               (row * SQUARE_SIZE, col * SQUARE_SIZE,
                                SQUARE_SIZE, SQUARE_SIZE))
    
    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, RED))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, WHITE))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)
    
    def move(self, piece, row, col):
        # Swap positions in board array
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)
        
        # Check if piece should become king
        if row == 0 and piece.color == WHITE:
            piece.make_king()
            self.white_kings += 1
        elif row == ROWS-1 and piece.color == RED:
            piece.make_king()
            self.red_kings += 1
    
    def get_piece(self, row, col):
        return self.board[row][col]
    
    def get_valid_moves(self, piece):
        moves = {}
        left = piece.col - 1
        right = piece.col + 1
        row = piece.row
        
        if piece.color == RED or piece.king:
            moves.update(self._traverse_left(row + 1, min(row + 3, ROWS), 1, piece.color, left))
            moves.update(self._traverse_right(row + 1, min(row + 3, ROWS), 1, piece.color, right))
        
        if piece.color == WHITE or piece.king:
            moves.update(self._traverse_left(row - 1, max(row - 3, -1), -1, piece.color, left))
            moves.update(self._traverse_right(row - 1, max(row - 3, -1), -1, piece.color, right))
        
        return moves
    
    def _traverse_left(self, start, stop, step, color, left, skipped=[]):
        moves = {}
        last = []
        
        for r in range(start, stop, step):
            if left < 0:
                break
            
            current = self.board[r][left]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, left)] = last + skipped
                else:
                    moves[(r, left)] = last
                
                if last:
                    if step == -1:
                        row = max(r - 3, -1)
                    else:
                        row = min(r + 3, ROWS)
                    moves.update(self._traverse_left(r + step, row, step, color, left - 1, skipped=last))
                    moves.update(self._traverse_right(r + step, row, step, color, left + 1, skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]
            
            left -= 1
        
        return moves
    
    def _traverse_right(self, start, stop, step, color, right, skipped=[]):
        moves = {}
        last = []
        
        for r in range(start, stop, step):
            if right >= COLS:
                break
            
            current = self.board[r][right]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, right)] = last + skipped
                else:
                    moves[(r, right)] = last
                
                if last:
                    if step == -1:
                        row = max(r - 3, -1)
                    else:
                        row = min(r + 3, ROWS)
                    moves.update(self._traverse_left(r + step, row, step, color, right - 1, skipped=last))
                    moves.update(self._traverse_right(r + step, row, step, color, right + 1, skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]
            
            right += 1
        
        return moves
    
    def remove(self, pieces):
        for piece in pieces:
            self.board[piece.row][piece.col] = 0
            if piece.color == RED:
                self.red_left -= 1
            else:
                self.white_left -= 1
    
    def winner(self):
        if self.red_left <= 0:
            return "White"
        elif self.white_left <= 0:
            return "Red"
        return None
    
    def draw(self, screen):
        self.draw_squares(screen)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(screen)

class Game:
    def __init__(self, screen):
        self._init()
        self.screen = screen
        self.selected = None
        self.valid_moves = {}
        
    def _init(self):
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}
        
    def reset(self):
        self._init()
        
    def select(self, row, col):
        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)
        
        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True
        
        return False
    
    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                self.board.remove(skipped)
            self.change_turn()
            return True
        return False
    
    def change_turn(self):
        self.valid_moves = {}
        self.turn = WHITE if self.turn == RED else RED
    
    def draw_valid_moves(self):
        for move in self.valid_moves:
            row, col = move
            x = col * SQUARE_SIZE + SQUARE_SIZE//2
            y = row * SQUARE_SIZE + SQUARE_SIZE//2
            pygame.draw.circle(self.screen, HIGHLIGHT, (x, y), 15)
    
    def update(self):
        self.board.draw(self.screen)
        self.draw_valid_moves()
        for row in self.board.board:
            for piece in row:
                if piece != 0:
                    piece.update()
    
    def get_board(self):
        return self.board
    
    def ai_move(self, board):
        self.board = board
        self.change_turn()
        
    def run(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                row = pos[1] // SQUARE_SIZE
                col = pos[0] // SQUARE_SIZE
                self.select(row, col)
        
        self.update()
        return self.board.winner()