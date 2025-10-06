# logger.py
import logging
from pathlib import Path

def get_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("gallery")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger  # Avoid duplicate handlers

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    fh = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    return logger

