import pygame
import sys
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BACKGROUND_COLOR
from src.game_manager import GameManager

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("小机器人搭桥计划")
    clock = pygame.time.Clock()
    game_manager = GameManager(screen)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game_manager.handle_event(event)
        
        game_manager.update()
        game_manager.draw()
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
