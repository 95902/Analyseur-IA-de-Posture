"""
Initialize database - create all tables
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.database import init_db, engine
from src.core.models import Base
from src.utils.logger import logger


def main():
    """Initialize database"""
    logger.info("Initializing database...")

    # Create all tables
    init_db()

    logger.info("Database tables created successfully!")
    logger.info(f"Database: {engine.url}")


if __name__ == "__main__":
    main()
