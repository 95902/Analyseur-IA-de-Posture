"""
Breed database management - characteristics, genetic predispositions, etc.
"""

import json
import os
from typing import Dict, List, Tuple, Optional
from datetime import date


class BreedDatabase:
    """
    Database of animal breeds with characteristics and genetic predispositions

    Data structure:
    {
        "Labrador Retriever": {
            "species": "dog",
            "size": "large",
            "avg_weight_kg": [25, 35],
            "avg_lifespan_years": [10, 12],
            "common_diseases": ["hip_dysplasia", "obesity", "ear_infections"],
            "genetic_predispositions": {
                "hip_dysplasia": 0.20,
                "elbow_dysplasia": 0.15,
                "obesity": 0.30
            },
            "activity_needs": "high",
            "grooming_needs": "medium"
        }
    }
    """

    def __init__(self, data_dir: str = "./data/breeds"):
        """
        Initialize breed database

        Args:
            data_dir: Directory containing breed JSON files
        """
        self.data_dir = data_dir
        self.breeds_data: Dict = {}
        self._load_breeds()

    def _load_breeds(self):
        """Load breed data from JSON files"""
        try:
            # Load dog breeds
            dogs_path = os.path.join(self.data_dir, "dogs.json")
            if os.path.exists(dogs_path):
                with open(dogs_path, 'r', encoding='utf-8') as f:
                    dogs_data = json.load(f)
                    self.breeds_data.update(dogs_data)

            # Load cat breeds
            cats_path = os.path.join(self.data_dir, "cats.json")
            if os.path.exists(cats_path):
                with open(cats_path, 'r', encoding='utf-8') as f:
                    cats_data = json.load(f)
                    self.breeds_data.update(cats_data)

        except Exception as e:
            print(f"Warning: Could not load breed data: {e}")
            self.breeds_data = self._get_default_breeds()

    def _get_default_breeds(self) -> Dict:
        """Return default breed data if files not found"""
        return {
            "Mixed Breed Dog": {
                "species": "dog",
                "size": "medium",
                "avg_weight_kg": [15, 25],
                "avg_lifespan_years": [12, 15],
                "common_diseases": ["dental_disease", "obesity"],
                "genetic_predispositions": {},
                "activity_needs": "medium",
                "grooming_needs": "medium"
            },
            "Domestic Shorthair": {
                "species": "cat",
                "size": "medium",
                "avg_weight_kg": [3.5, 5.5],
                "avg_lifespan_years": [12, 16],
                "common_diseases": ["dental_disease", "kidney_disease"],
                "genetic_predispositions": {},
                "activity_needs": "medium",
                "grooming_needs": "low"
            }
        }

    def get_breed_info(self, breed: str) -> Dict:
        """
        Get comprehensive information about a breed

        Args:
            breed: Breed name

        Returns:
            Dictionary with breed information
        """
        return self.breeds_data.get(breed, self._get_default_breed_info(breed))

    def _get_default_breed_info(self, breed: str) -> Dict:
        """Return default info for unknown breeds"""
        return {
            "species": "unknown",
            "size": "medium",
            "avg_weight_kg": [10, 20],
            "avg_lifespan_years": [10, 15],
            "common_diseases": [],
            "genetic_predispositions": {},
            "activity_needs": "medium",
            "grooming_needs": "medium"
        }

    def get_genetic_risks(self, breed: str) -> Dict[str, float]:
        """
        Get genetic risk predispositions for a breed

        Args:
            breed: Breed name

        Returns:
            Dictionary mapping disease name to probability (0-1)
        """
        breed_info = self.get_breed_info(breed)
        return breed_info.get('genetic_predispositions', {})

    def get_expected_lifespan(self, breed: str) -> Tuple[int, int]:
        """
        Get expected lifespan range for a breed

        Args:
            breed: Breed name

        Returns:
            Tuple of (min_years, max_years)
        """
        breed_info = self.get_breed_info(breed)
        lifespan = breed_info.get('avg_lifespan_years', [10, 15])
        return tuple(lifespan)

    def get_ideal_weight_range(self, breed: str) -> Tuple[float, float]:
        """
        Get ideal weight range for a breed

        Args:
            breed: Breed name

        Returns:
            Tuple of (min_kg, max_kg)
        """
        breed_info = self.get_breed_info(breed)
        weight_range = breed_info.get('avg_weight_kg', [10, 20])
        return tuple(weight_range)

    def get_common_diseases(self, breed: str) -> List[str]:
        """
        Get list of common diseases for a breed

        Args:
            breed: Breed name

        Returns:
            List of disease names
        """
        breed_info = self.get_breed_info(breed)
        return breed_info.get('common_diseases', [])

    def get_activity_needs(self, breed: str) -> str:
        """
        Get activity needs level for a breed

        Args:
            breed: Breed name

        Returns:
            Activity level ('low', 'medium', 'high')
        """
        breed_info = self.get_breed_info(breed)
        return breed_info.get('activity_needs', 'medium')

    def get_all_breeds(self, species: Optional[str] = None) -> List[str]:
        """
        Get list of all breeds, optionally filtered by species

        Args:
            species: Optional species filter ('dog' or 'cat')

        Returns:
            List of breed names
        """
        if species:
            return [
                breed for breed, info in self.breeds_data.items()
                if info.get('species') == species
            ]
        return list(self.breeds_data.keys())

    def is_large_breed(self, breed: str) -> bool:
        """
        Check if breed is considered large

        Args:
            breed: Breed name

        Returns:
            True if large breed
        """
        breed_info = self.get_breed_info(breed)
        size = breed_info.get('size', 'medium')
        return size in ['large', 'giant']

    def get_size_category(self, breed: str) -> str:
        """
        Get size category for a breed

        Args:
            breed: Breed name

        Returns:
            Size category ('small', 'medium', 'large', 'giant')
        """
        breed_info = self.get_breed_info(breed)
        return breed_info.get('size', 'medium')
