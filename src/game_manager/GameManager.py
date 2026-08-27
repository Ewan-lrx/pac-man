from typing import Any, Dict

class GameManager:
    def __init__(self, config: Dict[Any, Any]) -> None:
        try:
            self.highscore_file = config['highscore_filename']
            self.lives = config['lives']
            self.levels = config['level']
            self.pacgum_points = config['points_per_pacgum']
            self.super_pacgum_points = config['points_per_super_pacgum']
            self.ghost_points = config['points_per_ghost']
            self.seed = config['seed']
            self.level_max_time = config['level_max_time']
            self.current_level = 0
            self.validate_data()
        except Exception as e:
            raise e

    def validate_data(self) -> None:
        try:
            if not self.highscore_file:
                print("Invalid highscore_file, switching"
                      "to default value: 'highscore.json'")
                self.highscore_file = 'highscore.json'
            if int(self.lives) <= 0:
                print("Invalid lives value, switching"
                      "to default value: 3")
                self.lives = 3
            if not self.levels:
                print("Invalid levels, switching"
                      "to default value: width: 20, height: 20")
                self.levels = [{'width': 20, 'height': 20}]
            if int(self.pacgum_points) <= 0:
                print("Invalid pacgum_points, switching"
                      "to default value: 10")
                self.pacgum_points = 10
            if int(self.super_pacgum_points) <= 0:
                print("Invalid super_pacgum_points, switching"
                      "to default value: 50")
                self.super_pacgum_points = 50
            if int(self.ghost_points) <= 0:
                print("Invalid ghost_points, switching"
                      "to default value: 200")
                self.self.ghost_points = 200
            if int(self.seed) < 0:
                print("Invalid seed, switching"
                      "to default value: 42")
                self.seed = 42
            if int(self.level_max_time) <= 0:
                print("Invalid level_max_time, switching"
                      "to default value: 90s")
                self.level_max_time = 90
        except Exception as e:
            raise e
