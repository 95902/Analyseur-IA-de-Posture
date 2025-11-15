"""
Genetic risk prediction based on breed predispositions
"""

from typing import Dict, List
from ..core.models import Animal
from ..animals.breed_database import BreedDatabase


class GeneticRiskPredictor:
    """
    Predicts genetic health risks based on breed
    """

    def __init__(self, breed_database: BreedDatabase):
        """
        Initialize genetic risk predictor

        Args:
            breed_database: Breed database instance
        """
        self.breed_db = breed_database

    def calculate_genetic_risk(self, animal: Animal) -> float:
        """
        Calculate overall genetic risk score

        Args:
            animal: Animal instance

        Returns:
            Risk score 0-100
        """
        genetic_risks = self.breed_db.get_genetic_risks(animal.breed)

        if not genetic_risks:
            return 20  # Base risk for unknown breeds

        # Calculate weighted average of genetic predispositions
        # Weight by disease severity
        severity_weights = {
            'hip_dysplasia': 0.7,
            'elbow_dysplasia': 0.6,
            'cancer': 1.0,
            'heart_disease': 0.9,
            'kidney_disease': 0.8,
            'diabetes': 0.8,
            'obesity': 0.6,
            'arthritis': 0.5,
            'dental_disease': 0.3,
            'allergies': 0.4,
            'ear_infections': 0.3,
        }

        total_weighted_risk = 0
        total_weight = 0

        for disease, probability in genetic_risks.items():
            weight = severity_weights.get(disease, 0.5)
            total_weighted_risk += probability * weight * 100
            total_weight += weight

        if total_weight == 0:
            return 20

        # Average weighted risk
        avg_risk = total_weighted_risk / total_weight

        return min(avg_risk, 100)

    def get_high_risk_diseases(self, animal: Animal, threshold: float = 0.15) -> List[Dict]:
        """
        Get diseases with high genetic risk

        Args:
            animal: Animal instance
            threshold: Minimum probability to include (default 15%)

        Returns:
            List of high-risk diseases
        """
        genetic_risks = self.breed_db.get_genetic_risks(animal.breed)

        high_risks = []
        for disease, probability in genetic_risks.items():
            if probability >= threshold:
                high_risks.append({
                    'disease': disease,
                    'genetic_probability': probability,
                    'source': 'breed_predisposition'
                })

        # Sort by probability
        high_risks.sort(key=lambda x: x['genetic_probability'], reverse=True)

        return high_risks

    def compare_breed_risks(self, breed1: str, breed2: str) -> Dict:
        """
        Compare genetic risks between two breeds

        Args:
            breed1: First breed name
            breed2: Second breed name

        Returns:
            Comparison data
        """
        risks1 = self.breed_db.get_genetic_risks(breed1)
        risks2 = self.breed_db.get_genetic_risks(breed2)

        # Get all unique diseases
        all_diseases = set(list(risks1.keys()) + list(risks2.keys()))

        comparison = {}
        for disease in all_diseases:
            comparison[disease] = {
                'breed1_risk': risks1.get(disease, 0),
                'breed2_risk': risks2.get(disease, 0),
                'difference': risks1.get(disease, 0) - risks2.get(disease, 0)
            }

        return comparison
