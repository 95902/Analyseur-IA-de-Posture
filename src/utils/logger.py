"""
Logging configuration
"""

import logging
import sys
from pathlib import Path


def setup_logger(name: str = "ia_vet_advisor") -> logging.Logger:
    """
    Setup application logger

    Args:
        name: Logger name

    Returns:
        Configured logger
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    # Format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)

    # Add handler
    logger.addHandler(console_handler)

    return logger


# Default logger
logger = setup_logger()
