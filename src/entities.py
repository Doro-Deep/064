import pygame
import math
from .config import (
    WOOD_COLOR, SPRING_COLOR, BALLOON_COLOR, 
    WOOD_SIZE, SPRING_SIZE, BALLOON_RADIUS,
    GRAVITY, BALLOON_BUOYANCY, SPRING_BOUNCE
)

class Entity:
    def __init__(self, x, y, width, height, color):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.vx = 0
        self.vy = 0
        self.placed = False
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.get_rect())
        pygame.draw.rect(screen, (0, 0, 0), self.get_rect(), 2)
    
    def update(self):
        pass
    
    def is_point_inside(self, pos):
        return self.get_rect().collidepoint(pos)
    
    def start_drag(self, mouse_pos):
        self.dragging = True
        self.drag_offset_x = mouse_pos[0] - self.x
        self.drag_offset_y = mouse_pos[1] - self.y
    
    def drag(self, mouse_pos):
        if self.dragging:
            self.x = mouse_pos[0] - self.drag_offset_x
            self.y = mouse_pos[1] - self.drag_offset_y
    
    def stop_drag(self):
        self.dragging = False
        self.placed = True


class Wood(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, WOOD_SIZE[0], WOOD_SIZE[1], WOOD_COLOR)
        self.is_static = True
    
    def update(self):
        if not self.is_static:
            self.vy += GRAVITY
            self.x += self.vx
            self.y += self.vy


class Spring(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, SPRING_SIZE[0], SPRING_SIZE[1], SPRING_COLOR)
        self.compressed = False
        self.original_height = SPRING_SIZE[1]
        self.current_height = SPRING_SIZE[1]
        self.release_time = None
    
    def draw(self, screen):
        rect = pygame.Rect(self.x, self.y, self.width, self.current_height)
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, (0, 0, 0), rect, 2)
        
        line_spacing = 8
        y_start = self.y + 5
        while y_start < self.y + self.current_height - 5:
            pygame.draw.line(screen, (0, 0, 0), 
                           (self.x + 5, y_start), 
                           (self.x + self.width - 5, y_start), 2)
            y_start += line_spacing
    
    def compress(self):
        self.compressed = True
        self.current_height = int(self.original_height * 0.6)
        self.release_time = pygame.time.get_ticks() + 200
    
    def release(self):
        self.compressed = False
        self.current_height = self.original_height
        self.release_time = None
    
    def should_release(self):
        if self.release_time is None:
            return False
        return pygame.time.get_ticks() >= self.release_time
    
    def get_bounce_velocity(self):
        return SPRING_BOUNCE


class Balloon(Entity):
    def __init__(self, x, y):
        self.radius = BALLOON_RADIUS
        super().__init__(x - self.radius, y - self.radius, 
                        self.radius * 2, self.radius * 2, BALLOON_COLOR)
        self.string_length = 40
        self.attached_to = None
    
    def draw(self, screen):
        center_x = int(self.x + self.radius)
        center_y = int(self.y + self.radius)
        
        pygame.draw.circle(screen, self.color, (center_x, center_y), self.radius)
        pygame.draw.circle(screen, (0, 0, 0), (center_x, center_y), self.radius, 2)
        
        pygame.draw.polygon(screen, self.color, 
                          [(center_x - 8, center_y + self.radius),
                           (center_x, center_y + self.radius + 10),
                           (center_x + 8, center_y + self.radius)])
        
        if self.attached_to:
            attach_x = self.attached_to.x + self.attached_to.width / 2
            attach_y = self.attached_to.y
            pygame.draw.line(screen, (0, 0, 0), 
                           (center_x, center_y + self.radius + 10),
                           (int(attach_x), int(attach_y)), 2)
    
    def update(self):
        if self.attached_to:
            self.vy += GRAVITY + BALLOON_BUOYANCY
            self.x += self.vx
            self.y += self.vy
            
            max_float_height = 100
            if self.y < max_float_height:
                self.y = max_float_height
                self.vy = 0
    
    def is_point_inside(self, pos):
        center_x = self.x + self.radius
        center_y = self.y + self.radius
        distance = math.sqrt((pos[0] - center_x) ** 2 + (pos[1] - center_y) ** 2)
        return distance <= self.radius
    
    def start_drag(self, mouse_pos):
        self.dragging = True
        center_x = self.x + self.radius
        center_y = self.y + self.radius
        self.drag_offset_x = mouse_pos[0] - center_x
        self.drag_offset_y = mouse_pos[1] - center_y
    
    def drag(self, mouse_pos):
        if self.dragging:
            center_x = mouse_pos[0] - self.drag_offset_x
            center_y = mouse_pos[1] - self.drag_offset_y
            self.x = center_x - self.radius
            self.y = center_y - self.radius


class Platform(Entity):
    def __init__(self, x, y, width, height):
        from .config import PLATFORM_COLOR
        super().__init__(x, y, width, height, PLATFORM_COLOR)
        self.is_static = True
