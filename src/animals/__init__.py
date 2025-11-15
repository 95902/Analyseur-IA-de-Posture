"""Animal management package - Profiles, breeds, and health history"""

from .profile_manager import AnimalProfileManager
from .breed_database import BreedDatabase
from .health_history import HealthHistoryManager

__all__ = ["AnimalProfileManager", "BreedDatabase", "HealthHistoryManager"]
