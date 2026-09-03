from typing import Any, Dict, List
from .entities.pacgums import super_pacgum, pacgum
from .entities.ghost import Ghost
import MazeGenerator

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
            self.validate_data()
            self.current_level = 0
            self.player = Player(
            self.MazeGen = MazeGenerator(levels[self.current_level],
                                         False, (0, 0), (2, 2), self.seed)
            self.maze = self.MazeGen._maze
            self.respawn_pos = []
            self.get_spawn_pos()
            self.player = Player(self.respawn_pos[0])
            self.ghosts = []
            self.create_ghost()
            self.pacgums = []
            self.create_gums()
            self.score = 0
        except Exception as e:
            raise e

    def get_spawn_pos(self) -> None:
    """
    Calculate the position of each spawn for all the provided levels
    """
        try:
            for level in self.levels:
                spawn_pos = level['width'] / 2, level['height'] / 2
                while spawn_pos == 0:
                    spawn_pos[0] -= 1
                self.spawn_pos.append(spawn_pos)
        except Exception as e:
            print("ERROR: Cannot initialize spawn position")
            exit()


    def validate_data(self) -> None:
    """
    Checks if each provided data is valid, if not it uses a
    default value
    """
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

    def create_ghosts(self) -> None:
    """
    Creates the 4 ghosts:
    top left, top right, bottom left = random behavior ghosts,
    bottom right = aggressive behavior ghost
    """

        try:
            initial_pos = [(0, 0), (0, self.width - 1),
                           (self.height - 1, 0)]
            for i in range(3):
                self.ghosts.append(Ghost(initial_pos[i],
                                         self.player,
                                         False,
                                         self.maze)
            self.ghosts.append(Ghost((self.heigth - 1, self.width - 1),
                                     self.player,
                                     True,
                                     self.mazze)
        except Exception as e:
            print(f"ERROR: unable to initialize the ghosts entites: {e}")
            exit()

    def create_gums(self) -> None:
    """
    Creates the gums and supergums and place it on the maze.
    Supergums: on the 4 corners of the maze,
    Gums: on all the other cells of the maze
    """
        try:
            corner = [(0, 0), (self.width - 1, 0)
                      (0, self.height - 1),
                      (self.width - 1, self.height - 1)]
            for y in range(self.height):
                current_line = []
                for x in range self.width):
                    if tuple(x, y) in corner:
                        line.append(SuperPacgum((x, y))
                    else
                        line.append(Pacgum((x, y))
                self.pacgums.append(current_line)
    except Exception as e:
        print(f"ERROR: unable to create gums: {e}")
        exit()
