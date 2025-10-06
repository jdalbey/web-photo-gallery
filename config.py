# config.py
import configparser
from pathlib import Path


class Config:
    def __init__(self, input_dir, output_dir, log_file, thumbnail_size, large_size, media_mode):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.log_file = log_file
        self.thumbnail_size = thumbnail_size
        self.large_size = large_size
        self.media_mode = media_mode  # "copy" or "reference"


def load_config(path: str) -> Config:
    config = configparser.ConfigParser()
    config.read(path)

    input_dir = Path(config["gallery"]["input_dir"])
    output_dir = Path(config["gallery"]["output_dir"])
    log_file = Path(config["gallery"]["log_file"])

    # Read thumbnail size from the thumbnails section, with fallback
    thumbnail_size = int(config["thumbnails"].get("width", "150"))
    # Use a reasonable default for large size if it's not in config.ini
    large_size = int(config["gallery"].get("large_size", "1000"))
    media_mode = config["gallery"].get("media_mode", "copy")

    return Config(input_dir, output_dir, log_file, thumbnail_size, large_size, media_mode)