"""
Animal profile management - CRUD operations and calculations
"""

from datetime import date, datetime
from typing import Optional, List, Dict
from sqlalchemy.orm import Session

from ..core.models import Animal, User
from ..core.schemas import AnimalCreate, AnimalUpdate
from .breed_database import BreedDatabase


class AnimalProfileManager:
    """
    Manager for animal profiles with business logic
    """

    def __init__(self, db: Session, breed_database: BreedDatabase):
        """
        Initialize profile manager

        Args:
            db: Database session
            breed_database: Breed database instance
        """
        self.db = db
        self.breed_db = breed_database

    def create_animal(self, owner_id: int, animal_data: AnimalCreate) -> Animal:
        """
        Create new animal profile

        Args:
            owner_id: Owner user ID
            animal_data: Animal creation data

        Returns:
            Created animal instance
        """
        # Create animal
        animal = Animal(
            owner_id=owner_id,
            **animal_data.model_dump()
        )

        self.db.add(animal)
        self.db.commit()
        self.db.refresh(animal)

        return animal

    def get_animal(self, animal_id: int) -> Optional[Animal]:
        """
        Get animal by ID

        Args:
            animal_id: Animal ID

        Returns:
            Animal instance or None
        """
        return self.db.query(Animal).filter(Animal.id == animal_id).first()

    def get_user_animals(self, user_id: int) -> List[Animal]:
        """
        Get all animals for a user

        Args:
            user_id: User ID

        Returns:
            List of animal instances
        """
        return self.db.query(Animal).filter(Animal.owner_id == user_id).all()

    def update_animal(self, animal_id: int, update_data: AnimalUpdate) -> Animal:
        """
        Update animal profile

        Args:
            animal_id: Animal ID
            update_data: Update data

        Returns:
            Updated animal instance
        """
        animal = self.get_animal(animal_id)

        if not animal:
            raise ValueError(f"Animal {animal_id} not found")

        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(animal, field, value)

        self.db.commit()
        self.db.refresh(animal)

        return animal

    def delete_animal(self, animal_id: int) -> bool:
        """
        Delete animal profile

        Args:
            animal_id: Animal ID

        Returns:
            True if deleted
        """
        animal = self.get_animal(animal_id)

        if not animal:
            return False

        self.db.delete(animal)
        self.db.commit()

        return True

    def calculate_age(self, animal: Animal) -> float:
        """
        Calculate animal's age in years

        Args:
            animal: Animal instance

        Returns:
            Age in years (decimal)
        """
        today = date.today()
        age_days = (today - animal.birth_date).days
        age_years = age_days / 365.25
        return round(age_years, 1)

    def is_senior(self, animal: Animal) -> bool:
        """
        Determine if animal is senior

        Criteria:
        - Small dogs (<15kg): >10 years
        - Large dogs (>=15kg): >7 years
        - Cats: >10 years

        Args:
            animal: Animal instance

        Returns:
            True if senior
        """
        age = self.calculate_age(animal)

        if animal.species.value == 'dog':
            if animal.weight_kg < 15:
                return age > 10
            else:
                return age > 7
        elif animal.species.value == 'cat':
            return age > 10

        return False

    def is_overweight(self, animal: Animal) -> bool:
        """
        Check if animal is overweight compared to breed standard

        Args:
            animal: Animal instance

        Returns:
            True if overweight
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2

        # More than 20% above ideal weight
        return animal.weight_kg > ideal_weight * 1.2

    def get_weight_status(self, animal: Animal) -> str:
        """
        Get weight status description

        Args:
            animal: Animal instance

        Returns:
            Status: 'underweight', 'ideal', 'overweight', 'obese'
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2

        weight_ratio = animal.weight_kg / ideal_weight

        if weight_ratio < 0.85:
            return 'underweight'
        elif weight_ratio < 1.15:
            return 'ideal'
        elif weight_ratio < 1.30:
            return 'overweight'
        else:
            return 'obese'

    def add_vaccination(self, animal_id: int, vaccination: Dict) -> Animal:
        """
        Add vaccination record

        Args:
            animal_id: Animal ID
            vaccination: Vaccination data
                {
                    "vaccine": "rabies",
                    "date": "2024-01-15",
                    "next_due": "2025-01-15",
                    "veterinarian": "Dr. Smith"
                }

        Returns:
            Updated animal instance
        """
        animal = self.get_animal(animal_id)

        if not animal:
            raise ValueError(f"Animal {animal_id} not found")

        vaccinations = animal.vaccinations or []
        vaccinations.append(vaccination)
        animal.vaccinations = vaccinations

        self.db.commit()
        self.db.refresh(animal)

        return animal

    def add_surgery(self, animal_id: int, surgery: Dict) -> Animal:
        """
        Add surgery record

        Args:
            animal_id: Animal ID
            surgery: Surgery data

        Returns:
            Updated animal instance
        """
        animal = self.get_animal(animal_id)

        if not animal:
            raise ValueError(f"Animal {animal_id} not found")

        surgeries = animal.surgeries or []
        surgeries.append(surgery)
        animal.surgeries = surgeries

        self.db.commit()
        self.db.refresh(animal)

        return animal

    def get_vaccinations_due(self, animal: Animal) -> List[Dict]:
        """
        Get vaccinations that are due or overdue

        Args:
            animal: Animal instance

        Returns:
            List of overdue vaccinations
        """
        today = date.today()
        due_vaccinations = []

        vaccinations = animal.vaccinations or []

        for vacc in vaccinations:
            next_due = vacc.get('next_due')
            if next_due:
                if isinstance(next_due, str):
                    next_due = date.fromisoformat(next_due)

                if next_due <= today:
                    due_vaccinations.append(vacc)

        return due_vaccinations

    def update_weight(self, animal_id: int, new_weight: float) -> Animal:
        """
        Update animal weight and track change

        Args:
            animal_id: Animal ID
            new_weight: New weight in kg

        Returns:
            Updated animal instance
        """
        animal = self.get_animal(animal_id)

        if not animal:
            raise ValueError(f"Animal {animal_id} not found")

        old_weight = animal.weight_kg
        animal.weight_kg = new_weight

        # Could add to health records or weight history
        # For now just update

        self.db.commit()
        self.db.refresh(animal)

        return animal
