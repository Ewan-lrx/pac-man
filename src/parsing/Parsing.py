from typing import Any
import json


class Parsing:
    def __init__(self, config: str) -> None:
        self.config = config
        self.default = {
                "highscore_filename": "highscore",
                "level": [
                    {
                        "width": 20,
                        "height": 20
                        },
                    ],
                "lives": 3,
                "points_per_pacgum": 10,
                "points_per_super_pacgum": 50,
                "points_per_ghost": 200,
                "seed": 42,
                "level_max_time": 90
                }

    def parse_config(self) -> Any:
        try:
            result = []
            with open(self.config, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            if not lines:
                raise Exception(f"Error while opening {self.config}")
            for line in lines:
                if line.startswith('#'):
                    continue
                result.append(line.strip())
            json_file = "".join(result)
            if not json_file.strip():
                print("Empty JSON data: using default values")
                return self.default
            json_parsed = json.loads(json_file)
            return json_parsed
        except Exception as f:
            print(f"ERROR: {f}")
            raise
