from .entities import Platform, Wood, Spring, Balloon
from .robot import Robot
from .config import SCREEN_WIDTH, SCREEN_HEIGHT, GOAL_SIZE

class Level:
    def __init__(self, level_id, name, robot_start, goal_pos, platforms, materials):
        self.id = level_id
        self.name = name
        self.robot_start = robot_start
        self.goal_pos = goal_pos
        self.platforms = platforms
        self.materials = materials
        self.best_score = 0
        self.unlocked = level_id == 1


class LevelManager:
    def __init__(self):
        self.levels = self._create_levels()
        self.current_level_index = 0
    
    def _create_levels(self):
        levels = []
        
        level1 = Level(
            level_id=1,
            name="初学者之路",
            robot_start=(50, 520),
            goal_pos=(1000, 500),
            platforms=[
                Platform(0, 550, 300, 30),
                Platform(900, 550, 300, 30),
            ],
            materials={
                'wood': 3,
                'spring': 1,
                'balloon': 0
            }
        )
        levels.append(level1)
        
        level2 = Level(
            level_id=2,
            name="弹跳高手",
            robot_start=(50, 520),
            goal_pos=(1000, 300),
            platforms=[
                Platform(0, 550, 200, 30),
                Platform(600, 550, 200, 30),
                Platform(900, 350, 300, 30),
            ],
            materials={
                'wood': 2,
                'spring': 2,
                'balloon': 1
            }
        )
        levels.append(level2)
        
        level3 = Level(
            level_id=3,
            name="空中楼阁",
            robot_start=(50, 400),
            goal_pos=(1000, 200),
            platforms=[
                Platform(0, 430, 200, 30),
                Platform(400, 500, 200, 30),
                Platform(700, 380, 200, 30),
                Platform(900, 250, 300, 30),
            ],
            materials={
                'wood': 4,
                'spring': 1,
                'balloon': 2
            }
        )
        levels.append(level3)
        
        level4 = Level(
            level_id=4,
            name="气球大师",
            robot_start=(50, 520),
            goal_pos=(1000, 100),
            platforms=[
                Platform(0, 550, 200, 30),
                Platform(900, 150, 300, 30),
            ],
            materials={
                'wood': 2,
                'spring': 1,
                'balloon': 4
            }
        )
        levels.append(level4)
        
        level5 = Level(
            level_id=5,
            name="终极挑战",
            robot_start=(50, 520),
            goal_pos=(1050, 150),
            platforms=[
                Platform(0, 550, 150, 30),
                Platform(300, 480, 150, 30),
                Platform(500, 400, 150, 30),
                Platform(350, 280, 150, 30),
                Platform(700, 350, 150, 30),
                Platform(900, 200, 300, 30),
            ],
            materials={
                'wood': 5,
                'spring': 3,
                'balloon': 3
            }
        )
        levels.append(level5)
        
        return levels
    
    def get_current_level(self):
        if 0 <= self.current_level_index < len(self.levels):
            return self.levels[self.current_level_index]
        return None
    
    def next_level(self):
        if self.current_level_index < len(self.levels) - 1:
            self.current_level_index += 1
            return self.levels[self.current_level_index]
        return None
    
    def previous_level(self):
        if self.current_level_index > 0:
            self.current_level_index -= 1
            return self.levels[self.current_level_index]
        return None
    
    def set_level(self, index):
        if 0 <= index < len(self.levels):
            self.current_level_index = index
            return self.levels[self.current_level_index]
        return None
    
    def unlock_level(self, level_id):
        for level in self.levels:
            if level.id == level_id:
                level.unlocked = True
                break
    
    def set_best_score(self, level_id, score):
        for level in self.levels:
            if level.id == level_id and score > level.best_score:
                level.best_score = score
                break
    
    def get_total_levels(self):
        return len(self.levels)
