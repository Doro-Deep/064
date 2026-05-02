import pygame
import math
from .config import ROBOT_COLOR, ROBOT_SIZE, GRAVITY, SCREEN_WIDTH, SCREEN_HEIGHT

class Robot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = ROBOT_SIZE[0]
        self.height = ROBOT_SIZE[1]
        self.color = ROBOT_COLOR
        self.vx = 0
        self.vy = 0
        self.is_grounded = False
        self.start_x = x
        self.start_y = y
        self.is_moving = False
        self.is_falling = False
        self.has_won = False
        self.has_lost = False
        
        self.eye_angle = 0
        self.antenna_angle = 0
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def start(self):
        self.is_moving = True
        self.vx = 2
    
    def stop(self):
        self.is_moving = False
        self.vx = 0
    
    def update(self):
        if self.has_won or self.has_lost:
            return
        
        if not self.is_moving:
            return
        
        if not self.is_grounded:
            self.vy += GRAVITY
        
        self.x += self.vx
        self.y += self.vy
        
        self.eye_angle += 0.1
        self.antenna_angle = math.sin(pygame.time.get_ticks() * 0.005) * 0.3
        
        if self.y > SCREEN_HEIGHT + 100:
            self.has_lost = True
        
        if self.x < -50 or self.x > SCREEN_WIDTH + 50:
            self.has_lost = True
    
    def draw(self, screen):
        body_rect = pygame.Rect(self.x + 2, self.y + 8, self.width - 4, self.height - 8)
        pygame.draw.rect(screen, self.color, body_rect, border_radius=4)
        pygame.draw.rect(screen, (40, 80, 120), body_rect, 2, border_radius=4)
        
        head_rect = pygame.Rect(self.x + 4, self.y, self.width - 8, 16)
        pygame.draw.rect(screen, (100, 160, 220), head_rect, border_radius=3)
        pygame.draw.rect(screen, (40, 80, 120), head_rect, 2, border_radius=3)
        
        antenna_base_x = self.x + self.width // 2
        antenna_base_y = self.y
        antenna_end_x = antenna_base_x + int(math.sin(self.antenna_angle) * 8)
        antenna_end_y = antenna_base_y - 12
        pygame.draw.line(screen, (40, 80, 120), 
                        (antenna_base_x, antenna_base_y), 
                        (antenna_end_x, antenna_end_y), 2)
        pygame.draw.circle(screen, (255, 200, 0), (antenna_end_x, antenna_end_y), 3)
        
        eye_left_x = self.x + 8
        eye_right_x = self.x + self.width - 11
        eye_y = self.y + 6
        eye_radius = 3
        
        pupil_offset_x = int(math.sin(self.eye_angle) * 1)
        pupil_offset_y = int(math.cos(self.eye_angle) * 1)
        
        pygame.draw.circle(screen, (255, 255, 255), (eye_left_x, eye_y), eye_radius + 1)
        pygame.draw.circle(screen, (0, 0, 0), 
                          (eye_left_x + pupil_offset_x, eye_y + pupil_offset_y), 2)
        
        pygame.draw.circle(screen, (255, 255, 255), (eye_right_x, eye_y), eye_radius + 1)
        pygame.draw.circle(screen, (0, 0, 0), 
                          (eye_right_x + pupil_offset_x, eye_y + pupil_offset_y), 2)
        
        wheel_radius = 4
        wheel_y = self.y + self.height
        
        pygame.draw.circle(screen, (50, 50, 50), 
                          (int(self.x + 6), int(wheel_y - wheel_radius)), wheel_radius)
        pygame.draw.circle(screen, (50, 50, 50), 
                          (int(self.x + self.width - 6), int(wheel_y - wheel_radius)), wheel_radius)
        
        if self.has_won:
            self._draw_victory_effect(screen)
        elif self.has_lost:
            self._draw_defeat_effect(screen)
    
    def _draw_victory_effect(self, screen):
        center_x = int(self.x + self.width // 2)
        center_y = int(self.y + self.height // 2)
        for i in range(8):
            angle = i * math.pi / 4 + pygame.time.get_ticks() * 0.002
            distance = 20 + math.sin(pygame.time.get_ticks() * 0.005) * 5
            x = center_x + int(math.cos(angle) * distance)
            y = center_y + int(math.sin(angle) * distance)
            pygame.draw.circle(screen, (255, 215, 0), (x, y), 3)
    
    def _draw_defeat_effect(self, screen):
        center_x = int(self.x + self.width // 2)
        center_y = int(self.y + self.height // 2)
        pygame.draw.line(screen, (255, 0, 0), 
                        (center_x - 8, center_y - 8), 
                        (center_x + 8, center_y + 8), 3)
        pygame.draw.line(screen, (255, 0, 0), 
                        (center_x + 8, center_y - 8), 
                        (center_x - 8, center_y + 8), 3)
    
    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.vx = 0
        self.vy = 0
        self.is_grounded = False
        self.is_moving = False
        self.is_falling = False
        self.has_won = False
        self.has_lost = False
