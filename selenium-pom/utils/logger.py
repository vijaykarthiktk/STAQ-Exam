"""Simple logging: every step is printed on console AND saved to reports/logs/test-run.log"""
import logging

import config


def get_logger(name="STQA"):
    logger = logging.getLogger(name)
    if not logger.handlers:  # configure once only
        logger.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                                datefmt="%H:%M:%S")
        console = logging.StreamHandler()
        console.setFormatter(fmt)
        logger.addHandler(console)
        file_handler = logging.FileHandler(config.LOG_DIR / "test-run.log", encoding="utf-8")
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
        logger.propagate = False
    return logger
