"""
Nutrition advisor - personalized dietary recommendations
"""

from typing import Dict
from ..core.models import Animal
from ..animals.breed_database import BreedDatabase


class NutritionAdvisor:
    """Provides personalized nutrition recommendations"""

    def __init__(self, breed_database: BreedDatabase):
        self.breed_db = breed_database

    def get_recommendations(self, animal: Animal) -> Dict:
        """
        Get personalized nutrition recommendations

        Returns complete nutrition plan
        """
        age_years = self._calculate_age(animal)
        weight = animal.weight_kg
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2
        activity_level = animal.activity_level.value if animal.activity_level else 'medium'

        # Calculate daily calories
        calories = self._calculate_calories(weight, age_years, activity_level, animal.species.value)

        # Determine food type
        if age_years < 1:
            food_type = 'Puppy/Kitten formula'
        elif age_years > 7:
            food_type = 'Senior formula'
        else:
            food_type = 'Adult maintenance formula'

        # Weight management
        if weight > ideal_weight * 1.2:
            food_type += ' (Weight management)'
            calories = int(calories * 0.85)

        return {
            'daily_calories': calories,
            'recommended_food_type': food_type,
            'portion_size_grams': int(calories / 3.5),  # Approx 3.5 kcal/g
            'feeding_frequency': 2 if age_years > 1 else 3,
            'supplements': self._get_supplements(animal, age_years),
            'foods_to_avoid': self._get_foods_to_avoid(animal.species.value),
            'hydration_ml_per_day': int(weight * 50)
        }

    def _calculate_calories(self, weight: float, age: float, activity: str, species: str) -> int:
        """Calculate daily caloric needs"""
        # Base metabolic rate
        if species == 'dog':
            bmr = 70 * (weight ** 0.75)
        else:  # cat
            bmr = 100 * (weight ** 0.67)

        # Activity multiplier
        multipliers = {'low': 1.2, 'medium': 1.4, 'high': 1.6}
        calories = bmr * multipliers.get(activity, 1.4)

        # Age adjustment
        if age < 1:
            calories *= 1.5  # Growth
        elif age > 7:
            calories *= 0.9  # Senior

        return int(calories)

    def _get_supplements(self, animal: Animal, age: float) -> list:
        """Get recommended supplements"""
        supplements = []
        if age > 7:
            supplements.extend(['Glucosamine', 'Omega-3 fatty acids'])
        if animal.chronic_conditions:
            if 'arthritis' in str(animal.chronic_conditions).lower():
                supplements.append('Joint support formula')
        return supplements

    def _get_foods_to_avoid(self, species: str) -> list:
        """Get dangerous foods list"""
        common = ['Chocolate', 'Grapes/raisins', 'Onions', 'Garlic', 'Xylitol']
        if species == 'dog':
            return common + ['Macadamia nuts', 'Avocado']
        else:
            return common + ['Milk/dairy', 'Raw fish']

    def _calculate_age(self, animal: Animal) -> float:
        from datetime import date
        return (date.today() - animal.birth_date).days / 365.25
