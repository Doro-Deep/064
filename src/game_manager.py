import pygame
import math
from .config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR, GROUND_COLOR,
    GOAL_COLOR, GOAL_SIZE, WOOD_SIZE, SPRING_SIZE, BALLOON_RADIUS,
    STAR_1_MIN, STAR_2_MIN, STAR_3_MIN,
    WHITE, BLACK, GRAY, DARK_GRAY, GREEN, RED
)
from .entities import Wood, Spring, Balloon, Platform
from .robot import Robot
from .level_manager import LevelManager

class GameState:
    MENU = "menu"
    PLAYING = "playing"
    DRAGGING = "dragging"
    RUNNING = "running"
    WIN = "win"
    LOSE = "lose"
    LEVEL_SELECT = "level_select"

class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.level_manager = LevelManager()
        self.state = GameState.MENU
        
        self.robot = None
        self.platforms = []
        self.placed_entities = []
        self.available_materials = {'wood': 0, 'spring': 0, 'balloon': 0}
        self.original_materials = {'wood': 0, 'spring': 0, 'balloon': 0}
        
        self.dragging_entity = None
        self.selected_material_type = None
        
        self.goal_rect = None
        
        self.ui_buttons = []
        self.material_previews = []
        
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        
        self._init_fonts()
        self._init_ui()
    
    def _init_fonts(self):
        pygame.font.init()
        
        import os
        
        font_files = [
            ('msyh.ttc', '微软雅黑'),
            ('msyhbd.ttc', '微软雅黑粗体'),
            ('simhei.ttf', '黑体'),
            ('simsun.ttc', '宋体'),
            ('simkai.ttf', '楷体'),
            ('simfang.ttf', '仿宋'),
            ('msyhl.ttc', '微软雅黑细体'),
        ]
        
        windows_font_dirs = [
            'C:\\Windows\\Fonts',
            os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
        ]
        
        selected_font_path = None
        
        for font_dir in windows_font_dirs:
            if os.path.exists(font_dir):
                for font_file, font_name in font_files:
                    font_path = os.path.join(font_dir, font_file)
                    if os.path.exists(font_path):
                        try:
                            test_font = pygame.font.Font(font_path, 20)
                            if test_font:
                                selected_font_path = font_path
                                break
                        except:
                            continue
                if selected_font_path:
                    break
        
        if not selected_font_path:
            try:
                font_path = pygame.font.match_font('microsoftyahei')
                if font_path:
                    test_font = pygame.font.Font(font_path, 20)
                    if test_font:
                        selected_font_path = font_path
            except:
                pass
        
        if not selected_font_path:
            try:
                font_path = pygame.font.match_font('simhei')
                if font_path:
                    test_font = pygame.font.Font(font_path, 20)
                    if test_font:
                        selected_font_path = font_path
            except:
                pass
        
        if selected_font_path:
            try:
                self.font_large = pygame.font.Font(selected_font_path, 48)
                self.font_medium = pygame.font.Font(selected_font_path, 32)
                self.font_small = pygame.font.Font(selected_font_path, 20)
                return
            except:
                pass
        
        try:
            chinese_fonts = [
                'microsoftyahei',
                'simhei',
                'simsun',
            ]
            for font_name in chinese_fonts:
                try:
                    font_path = pygame.font.match_font(font_name)
                    if font_path:
                        self.font_large = pygame.font.Font(font_path, 48)
                        self.font_medium = pygame.font.Font(font_path, 32)
                        self.font_small = pygame.font.Font(font_path, 20)
                        return
                except:
                    continue
        except:
            pass
        
        try:
            self.font_large = pygame.font.SysFont(None, 48)
            self.font_medium = pygame.font.SysFont(None, 32)
            self.font_small = pygame.font.SysFont(None, 20)
        except:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 32)
            self.font_small = pygame.font.Font(None, 20)
    
    def _init_ui(self):
        self.ui_buttons = []
        
        play_button = {
            'rect': pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 30, 200, 60),
            'text': '开始游戏',
            'action': 'start_game',
            'color': (76, 175, 80),
            'state': [GameState.MENU]
        }
        self.ui_buttons.append(play_button)
        
        level_select_button = {
            'rect': pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 50, 200, 60),
            'text': '选择关卡',
            'action': 'show_levels',
            'color': (33, 150, 243),
            'state': [GameState.MENU]
        }
        self.ui_buttons.append(level_select_button)
        
        run_button = {
            'rect': pygame.Rect(SCREEN_WIDTH - 160, 10, 70, 40),
            'text': '运行',
            'action': 'run_simulation',
            'color': (76, 175, 80),
            'state': [GameState.PLAYING, GameState.DRAGGING]
        }
        self.ui_buttons.append(run_button)
        
        reset_button = {
            'rect': pygame.Rect(SCREEN_WIDTH - 80, 10, 70, 40),
            'text': '重置',
            'action': 'reset_level',
            'color': (244, 67, 54),
            'state': [GameState.PLAYING, GameState.DRAGGING, GameState.RUNNING, GameState.WIN, GameState.LOSE]
        }
        self.ui_buttons.append(reset_button)
        
        next_level_button = {
            'rect': pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 + 20, 150, 50),
            'text': '下一关',
            'action': 'next_level',
            'color': (76, 175, 80),
            'state': [GameState.WIN]
        }
        self.ui_buttons.append(next_level_button)
        
        retry_button = {
            'rect': pygame.Rect(SCREEN_WIDTH // 2 - 170, SCREEN_HEIGHT // 2 + 20, 150, 50),
            'text': '重试',
            'action': 'reset_level',
            'color': (255, 193, 7),
            'state': [GameState.LOSE]
        }
        self.ui_buttons.append(retry_button)
        
        menu_button = {
            'rect': pygame.Rect(10, 10, 70, 40),
            'text': '菜单',
            'action': 'back_to_menu',
            'color': (96, 125, 139),
            'state': [GameState.PLAYING, GameState.DRAGGING, GameState.RUNNING, GameState.WIN, GameState.LOSE]
        }
        self.ui_buttons.append(menu_button)
    
    def _load_level(self, level):
        if not level:
            return
        
        self.robot = Robot(level.robot_start[0], level.robot_start[1])
        self.platforms = level.platforms.copy()
        self.placed_entities = []
        self.available_materials = level.materials.copy()
        self.original_materials = level.materials.copy()
        
        self.goal_rect = pygame.Rect(
            level.goal_pos[0], level.goal_pos[1],
            GOAL_SIZE[0], GOAL_SIZE[1]
        )
        
        self._update_material_previews()
        self.state = GameState.PLAYING
    
    def _update_material_previews(self):
        self.material_previews = []
        
        start_x = 100
        y = SCREEN_HEIGHT - 80
        spacing = 120
        
        material_types = [
            {'type': 'wood', 'name': '木板', 'count_key': 'wood'},
            {'type': 'spring', 'name': '弹簧', 'count_key': 'spring'},
            {'type': 'balloon', 'name': '气球', 'count_key': 'balloon'}
        ]
        
        for i, mat in enumerate(material_types):
            count = self.available_materials.get(mat['count_key'], 0)
            preview = {
                'type': mat['type'],
                'name': mat['name'],
                'rect': pygame.Rect(start_x + i * spacing, y, 100, 60),
                'count': count,
                'available': count > 0
            }
            self.material_previews.append(preview)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._handle_mouse_down(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self._handle_mouse_up(event.pos)
        
        elif event.type == pygame.MOUSEMOTION:
            self._handle_mouse_motion(event.pos)
    
    def _handle_mouse_down(self, pos):
        for button in self.ui_buttons:
            if self.state in button['state'] and button['rect'].collidepoint(pos):
                self._handle_button_click(button['action'])
                return
        
        if self.state in [GameState.PLAYING, GameState.DRAGGING]:
            for entity in reversed(self.placed_entities):
                if entity.is_point_inside(pos) and not entity.dragging:
                    self.dragging_entity = entity
                    entity.start_drag(pos)
                    self.state = GameState.DRAGGING
                    return
            
            for preview in self.material_previews:
                if preview['rect'].collidepoint(pos) and preview['available']:
                    self._create_material(preview['type'], pos)
                    return
    
    def _handle_mouse_up(self, pos):
        if self.dragging_entity:
            if self._is_in_material_panel(pos):
                self._recycle_material(self.dragging_entity)
            else:
                self.dragging_entity.stop_drag()
            self.dragging_entity = None
            self.state = GameState.PLAYING
    
    def _get_material_panel_rect(self):
        return pygame.Rect(80, SCREEN_HEIGHT - 90, SCREEN_WIDTH - 200, 80)
    
    def _is_in_material_panel(self, pos):
        panel_rect = self._get_material_panel_rect()
        return panel_rect.collidepoint(pos)
    
    def _recycle_material(self, entity):
        from .entities import Wood, Spring, Balloon
        
        material_type = None
        if isinstance(entity, Wood):
            material_type = 'wood'
        elif isinstance(entity, Spring):
            material_type = 'spring'
        elif isinstance(entity, Balloon):
            material_type = 'balloon'
        
        if material_type:
            if entity in self.placed_entities:
                self.placed_entities.remove(entity)
            self.available_materials[material_type] += 1
            self._update_material_previews()
    
    def _handle_mouse_motion(self, pos):
        if self.dragging_entity:
            self.dragging_entity.drag(pos)
    
    def _create_material(self, material_type, pos):
        entity = None
        if material_type == 'wood':
            entity = Wood(pos[0] - WOOD_SIZE[0] // 2, pos[1] - WOOD_SIZE[1] // 2)
        elif material_type == 'spring':
            entity = Spring(pos[0] - SPRING_SIZE[0] // 2, pos[1] - SPRING_SIZE[1] // 2)
        elif material_type == 'balloon':
            entity = Balloon(pos[0], pos[1])
        
        if entity:
            entity.start_drag(pos)
            self.placed_entities.append(entity)
            self.dragging_entity = entity
            self.available_materials[material_type] -= 1
            self._update_material_previews()
            self.state = GameState.DRAGGING
    
    def _handle_button_click(self, action):
        if action == 'start_game':
            self.level_manager.set_level(0)
            self._load_level(self.level_manager.get_current_level())
        
        elif action == 'show_levels':
            self.state = GameState.LEVEL_SELECT
        
        elif action == 'run_simulation':
            if self.robot and self.state in [GameState.PLAYING, GameState.DRAGGING]:
                self.robot.start()
                self.state = GameState.RUNNING
        
        elif action == 'reset_level':
            current_level = self.level_manager.get_current_level()
            if current_level:
                self._load_level(current_level)
        
        elif action == 'next_level':
            next_level = self.level_manager.next_level()
            if next_level:
                self._load_level(next_level)
            else:
                self.state = GameState.MENU
        
        elif action == 'back_to_menu':
            self.state = GameState.MENU
    
    def update(self):
        if self.state == GameState.RUNNING:
            if self.robot:
                self.robot.update()
            
            for entity in self.placed_entities:
                if hasattr(entity, 'update'):
                    entity.update()
            
            self._check_collisions()
            
            for entity in self.placed_entities:
                if isinstance(entity, Spring) and entity.should_release():
                    entity.release()
            
            if self.robot and self.robot.has_won:
                self.state = GameState.WIN
                self._update_score()
            elif self.robot and self.robot.has_lost:
                self.state = GameState.LOSE
    
    def _check_collisions(self):
        if not self.robot:
            return
        
        robot_rect = self.robot.get_rect()
        
        if self.goal_rect and robot_rect.colliderect(self.goal_rect):
            self.robot.has_won = True
            return
        
        self.robot.is_grounded = False
        
        all_platforms = self.platforms + [e for e in self.placed_entities if isinstance(e, Wood)]
        
        for platform in all_platforms:
            plat_rect = platform.get_rect()
            if robot_rect.colliderect(plat_rect):
                self._resolve_platform_collision(platform)
        
        for entity in self.placed_entities:
            if isinstance(entity, Spring):
                spring_rect = pygame.Rect(entity.x, entity.y, entity.width, entity.current_height)
                if robot_rect.colliderect(spring_rect):
                    if self.robot.vy > 0:
                        self.robot.vy = entity.get_bounce_velocity()
                        entity.compress()
                    else:
                        self._resolve_platform_collision(entity)
    
    def _resolve_platform_collision(self, platform):
        robot_rect = self.robot.get_rect()
        plat_rect = platform.get_rect()
        
        overlap_left = robot_rect.right - plat_rect.left
        overlap_right = plat_rect.right - robot_rect.left
        overlap_top = robot_rect.bottom - plat_rect.top
        overlap_bottom = plat_rect.bottom - robot_rect.top
        
        min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
        
        if min_overlap == overlap_top and self.robot.vy >= 0:
            self.robot.y = plat_rect.top - self.robot.height
            self.robot.vy = 0
            self.robot.is_grounded = True
        
        elif min_overlap == overlap_bottom and self.robot.vy < 0:
            self.robot.y = plat_rect.bottom
            self.robot.vy = 0
        
        elif min_overlap == overlap_left:
            self.robot.x = plat_rect.left - self.robot.width
        
        elif min_overlap == overlap_right:
            self.robot.x = plat_rect.right
    
    def _update_score(self):
        current_level = self.level_manager.get_current_level()
        if not current_level:
            return
        
        used_materials = (
            self.original_materials['wood'] - self.available_materials['wood'] +
            self.original_materials['spring'] - self.available_materials['spring'] +
            self.original_materials['balloon'] - self.available_materials['balloon']
        )
        
        unused_materials = (
            self.available_materials['wood'] +
            self.available_materials['spring'] +
            self.available_materials['balloon']
        )
        
        stars = 1
        if unused_materials >= STAR_1_MIN:
            stars = 2
        if unused_materials >= STAR_3_MIN:
            stars = 3
        
        if stars > current_level.best_score:
            self.level_manager.set_best_score(current_level.id, stars)
        
        if stars >= 1:
            self.level_manager.unlock_level(current_level.id + 1)
    
    def draw(self):
        self.screen.fill(BACKGROUND_COLOR)
        
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.LEVEL_SELECT:
            self._draw_level_select()
        else:
            self._draw_game()
    
    def _draw_menu(self):
        title = self.font_large.render("小机器人搭桥计划", True, (50, 50, 100))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("使用木板、弹簧和气球帮助小机器人到达终点！", True, (80, 80, 120))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60))
        self.screen.blit(subtitle, subtitle_rect)
        
        for button in self.ui_buttons:
            if self.state in button['state']:
                self._draw_button(button)
    
    def _draw_level_select(self):
        title = self.font_large.render("选择关卡", True, (50, 50, 100))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        cols = 3
        rows = 2
        start_x = SCREEN_WIDTH // 2 - (cols * 130) // 2
        start_y = 150
        
        for i, level in enumerate(self.level_manager.levels):
            col = i % cols
            row = i // cols
            x = start_x + col * 150
            y = start_y + row * 180
            
            rect = pygame.Rect(x, y, 120, 150)
            
            if level.unlocked:
                color = (100, 180, 255)
            else:
                color = (150, 150, 150)
            
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, (50, 50, 100), rect, 3, border_radius=10)
            
            level_num = self.font_medium.render(f"第 {level.id} 关", True, (50, 50, 100))
            level_num_rect = level_num.get_rect(center=(x + 60, y + 30))
            self.screen.blit(level_num, level_num_rect)
            
            name = self.font_small.render(level.name, True, (50, 50, 100))
            name_rect = name.get_rect(center=(x + 60, y + 55))
            self.screen.blit(name, name_rect)
            
            if level.best_score > 0:
                self._draw_stars(x + 60, y + 95, level.best_score, 20)
            
            if not level.unlocked:
                lock = self.font_large.render("🔒", True, (100, 100, 100))
                lock_rect = lock.get_rect(center=(x + 60, y + 110))
                self.screen.blit(lock, lock_rect)
            
            mouse_pos = pygame.mouse.get_pos()
            if rect.collidepoint(mouse_pos) and level.unlocked:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=10)
                
                if pygame.mouse.get_pressed()[0]:
                    self.level_manager.set_level(i)
                    self._load_level(level)
        
        back_button = pygame.Rect(SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 80, 150, 50)
        pygame.draw.rect(self.screen, (96, 125, 139), back_button, border_radius=8)
        pygame.draw.rect(self.screen, (50, 50, 100), back_button, 2, border_radius=8)
        
        back_text = self.font_medium.render("返回", True, WHITE)
        back_text_rect = back_text.get_rect(center=back_button.center)
        self.screen.blit(back_text, back_text_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        if back_button.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
            self.state = GameState.MENU
    
    def _draw_game(self):
        pygame.draw.rect(self.screen, GROUND_COLOR, 
                        (0, SCREEN_HEIGHT - 20, SCREEN_WIDTH, 20))
        
        if self.goal_rect:
            pygame.draw.rect(self.screen, GOAL_COLOR, self.goal_rect)
            pygame.draw.rect(self.screen, (200, 160, 0), self.goal_rect, 3)
            
            flag_x = self.goal_rect.centerx
            flag_y = self.goal_rect.top
            pygame.draw.line(self.screen, (80, 50, 20), 
                           (flag_x, flag_y), (flag_x, flag_y - 50), 3)
            
            flag_points = [
                (flag_x, flag_y - 50),
                (flag_x + 35, flag_y - 40),
                (flag_x, flag_y - 30)
            ]
            pygame.draw.polygon(self.screen, (255, 100, 100), flag_points)
        
        for platform in self.platforms:
            platform.draw(self.screen)
        
        for entity in self.placed_entities:
            entity.draw(self.screen)
        
        if self.robot:
            self.robot.draw(self.screen)
        
        self._draw_material_panel()
        
        for button in self.ui_buttons:
            if self.state in button['state']:
                self._draw_button(button)
        
        self._draw_level_info()
        
        if self.state == GameState.WIN:
            self._draw_win_panel()
        elif self.state == GameState.LOSE:
            self._draw_lose_panel()
    
    def _draw_material_panel(self):
        panel_rect = pygame.Rect(80, SCREEN_HEIGHT - 90, SCREEN_WIDTH - 200, 80)
        pygame.draw.rect(self.screen, (240, 240, 245), panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, (180, 180, 200), panel_rect, 2, border_radius=10)
        
        title = self.font_small.render("材料库（点击选择后放置）", True, (80, 80, 100))
        self.screen.blit(title, (90, SCREEN_HEIGHT - 85))
        
        for preview in self.material_previews:
            color = preview['available'] and (220, 220, 240) or (180, 180, 180)
            pygame.draw.rect(self.screen, color, preview['rect'], border_radius=8)
            
            if preview['type'] == 'wood':
                wood_rect = pygame.Rect(
                    preview['rect'].centerx - 30,
                    preview['rect'].centery - 5,
                    60, 10
                )
                pygame.draw.rect(self.screen, (139, 119, 101), wood_rect)
                pygame.draw.rect(self.screen, (80, 60, 40), wood_rect, 1)
            
            elif preview['type'] == 'spring':
                spring_rect = pygame.Rect(
                    preview['rect'].centerx - 15,
                    preview['rect'].centery - 15,
                    30, 30
                )
                pygame.draw.rect(self.screen, (255, 165, 0), spring_rect)
                pygame.draw.rect(self.screen, (180, 120, 0), spring_rect, 1)
                
                for y in range(spring_rect.top + 5, spring_rect.bottom - 5, 8):
                    pygame.draw.line(self.screen, (100, 80, 0),
                                   (spring_rect.left + 3, y),
                                   (spring_rect.right - 3, y), 1)
            
            elif preview['type'] == 'balloon':
                pygame.draw.circle(self.screen, (255, 99, 71),
                                  (preview['rect'].centerx, preview['rect'].centery - 5), 15)
                pygame.draw.circle(self.screen, (180, 60, 40),
                                  (preview['rect'].centerx, preview['rect'].centery - 5), 15, 1)
                
                pygame.draw.polygon(self.screen, (255, 99, 71),
                    [(preview['rect'].centerx - 5, preview['rect'].centery + 8),
                     (preview['rect'].centerx, preview['rect'].centery + 15),
                     (preview['rect'].centerx + 5, preview['rect'].centery + 8)])
            
            count_text = self.font_small.render(f"x{preview['count']}", True, 
                                                preview['available'] and (50, 50, 100) or (120, 120, 120))
            count_rect = count_text.get_rect(midtop=(preview['rect'].centerx, preview['rect'].bottom - 20))
            self.screen.blit(count_text, count_rect)
    
    def _draw_button(self, button):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = button['rect'].collidepoint(mouse_pos)
        
        color = button['color']
        if is_hovered:
            color = tuple(min(c + 30, 255) for c in color)
        
        pygame.draw.rect(self.screen, color, button['rect'], border_radius=8)
        pygame.draw.rect(self.screen, (50, 50, 80), button['rect'], 2, border_radius=8)
        
        text = self.font_small.render(button['text'], True, WHITE)
        text_rect = text.get_rect(center=button['rect'].center)
        self.screen.blit(text, text_rect)
    
    def _draw_level_info(self):
        current_level = self.level_manager.get_current_level()
        if not current_level:
            return
        
        info_text = f"第 {current_level.id} 关: {current_level.name}"
        text = self.font_medium.render(info_text, True, (50, 50, 100))
        self.screen.blit(text, (100, 15))
        
        if current_level.best_score > 0:
            self._draw_stars(SCREEN_WIDTH // 2, 25, current_level.best_score, 15)
    
    def _draw_stars(self, x, y, count, size):
        for i in range(3):
            star_x = x - 30 + i * 30
            color = (255, 215, 0) if i < count else (180, 180, 180)
            self._draw_star(star_x, y, size, color)
    
    def _draw_star(self, x, y, size, color):
        points = []
        for i in range(5):
            angle = math.radians(i * 72 - 90)
            outer_x = x + math.cos(angle) * size
            outer_y = y + math.sin(angle) * size
            points.append((outer_x, outer_y))
            
            inner_angle = math.radians(i * 72 + 36 - 90)
            inner_x = x + math.cos(inner_angle) * (size * 0.4)
            inner_y = y + math.sin(inner_angle) * (size * 0.4)
            points.append((inner_x, inner_y))
        
        pygame.draw.polygon(self.screen, color, points)
    
    def _draw_win_panel(self):
        current_level = self.level_manager.get_current_level()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        panel_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150, 400, 300)
        pygame.draw.rect(self.screen, (245, 245, 250), panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (100, 150, 100), panel_rect, 4, border_radius=15)
        
        title = self.font_large.render("🎉 恭喜通关！", True, (76, 175, 80))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(title, title_rect)
        
        unused_materials = (
            self.available_materials['wood'] +
            self.available_materials['spring'] +
            self.available_materials['balloon']
        )
        
        stars = 1
        if unused_materials >= STAR_1_MIN:
            stars = 2
        if unused_materials >= STAR_3_MIN:
            stars = 3
        
        self._draw_stars(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30, stars, 30)
        
        info = self.font_medium.render(f"剩余材料: {unused_materials} 个", True, (80, 80, 100))
        info_rect = info.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(info, info_rect)
        
        for button in self.ui_buttons:
            if self.state in button['state']:
                self._draw_button(button)
    
    def _draw_lose_panel(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        panel_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150, 400, 300)
        pygame.draw.rect(self.screen, (245, 245, 250), panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (200, 100, 100), panel_rect, 4, border_radius=15)
        
        title = self.font_large.render("💔 挑战失败", True, (244, 67, 54))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title, title_rect)
        
        message = self.font_medium.render("小机器人掉下去了...", True, (80, 80, 100))
        message_rect = message.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(message, message_rect)
        
        hint = self.font_small.render("调整材料位置再试一次吧！", True, (120, 120, 140))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(hint, hint_rect)
        
        for button in self.ui_buttons:
            if self.state in button['state']:
                self._draw_button(button)
