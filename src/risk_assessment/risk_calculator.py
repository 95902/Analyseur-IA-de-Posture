"""
Main risk calculator - combines all risk factors into comprehensive assessment
"""

from datetime import date
from typing import Dict, List
import numpy as np

from ..core.models import Animal
from ..animals.breed_database import BreedDatabase
from .genetic_predictor import GeneticRiskPredictor
from .obesity_analyzer import ObesityAnalyzer
from .activity_analyzer import ActivityAnalyzer


class RiskCalculator:
    """
    Main risk calculator for comprehensive animal health risk assessment

    Combines multiple risk factors:
    1. Genetic risk (breed-specific)
    2. Age risk
    3. Weight/obesity risk
    4. Medical history risk
    5. Lifestyle/activity risk
    6. Environmental risk

    Output: Risk score 0-100 with category (low/medium/high)
    """

    def __init__(
        self,
        breed_database: BreedDatabase,
        disease_predictor: 'DiseasePredictor' = None
    ):
        """
        Initialize risk calculator

        Args:
            breed_database: Breed database instance
            disease_predictor: Optional ML disease predictor
        """
        self.breed_db = breed_database
        self.disease_predictor = disease_predictor
        self.genetic_predictor = GeneticRiskPredictor(breed_database)
        self.obesity_analyzer = ObesityAnalyzer(breed_database)
        self.activity_analyzer = ActivityAnalyzer(breed_database)

    def calculate_comprehensive_risk(self, animal: Animal) -> Dict:
        """
        Calculate comprehensive risk assessment

        Returns:
            {
                'global_risk_score': 45.5,
                'risk_category': 'medium',
                'components': {
                    'genetic': 30.0,
                    'age': 20.0,
                    'weight': 60.0,
                    'medical_history': 40.0,
                    'lifestyle': 25.0,
                    'environment': 15.0
                },
                'top_risks': [...],
                'recommendations': [...]
            }
        """
        # Calculate individual risk components
        genetic_score = self._calculate_genetic_risk(animal)
        age_score = self._calculate_age_risk(animal)
        weight_score = self.obesity_analyzer.calculate_obesity_risk(animal)
        history_score = self._calculate_history_risk(animal)
        lifestyle_score = self.activity_analyzer.calculate_activity_risk(animal)
        env_score = self._calculate_environmental_risk(animal)

        # Weighted global score
        global_score = (
            genetic_score * 0.25 +
            age_score * 0.20 +
            weight_score * 0.15 +
            history_score * 0.20 +
            lifestyle_score * 0.10 +
            env_score * 0.10
        )

        # Determine category
        if global_score < 30:
            category = 'low'
        elif global_score < 60:
            category = 'medium'
        else:
            category = 'high'

        # Get top predicted diseases
        top_risks = []
        if self.disease_predictor:
            top_risks = self.disease_predictor.predict_top_diseases(animal, n=5)

        # Generate recommendations
        recommendations = self._generate_recommendations(animal, {
            'genetic': genetic_score,
            'age': age_score,
            'weight': weight_score,
            'history': history_score,
            'lifestyle': lifestyle_score
        })

        return {
            'global_risk_score': round(global_score, 1),
            'risk_category': category,
            'components': {
                'genetic': round(genetic_score, 1),
                'age': round(age_score, 1),
                'weight': round(weight_score, 1),
                'medical_history': round(history_score, 1),
                'lifestyle': round(lifestyle_score, 1),
                'environment': round(env_score, 1)
            },
            'top_risks': top_risks,
            'recommendations': recommendations
        }

    def _calculate_genetic_risk(self, animal: Animal) -> float:
        """
        Calculate genetic risk based on breed predispositions

        Returns:
            Risk score 0-100
        """
        return self.genetic_predictor.calculate_genetic_risk(animal)

    def _calculate_age_risk(self, animal: Animal) -> float:
        """
        Calculate risk based on age

        Risk increases exponentially with age

        Returns:
            Risk score 0-100
        """
        age = self._calculate_age_years(animal)
        expected_lifespan = self.breed_db.get_expected_lifespan(animal.breed)
        max_lifespan = expected_lifespan[1]

        # Age ratio
        age_ratio = age / max_lifespan

        # Non-linear scoring
        if age_ratio < 0.3:
            return 10  # Young
        elif age_ratio < 0.5:
            return 20  # Adult
        elif age_ratio < 0.7:
            return 40  # Mature
        elif age_ratio < 0.9:
            return 70  # Senior
        else:
            return 90  # Very old

    def _calculate_history_risk(self, animal: Animal) -> float:
        """
        Calculate risk based on medical history

        Factors:
        - Number of chronic conditions
        - Number of surgeries
        - Number of hospitalizations
        - Medication count

        Returns:
            Risk score 0-100
        """
        score = 0

        # Chronic conditions (0-40 points)
        chronic_count = len(animal.chronic_conditions or [])
        score += min(chronic_count * 15, 40)

        # Surgeries (0-30 points)
        surgery_count = len(animal.surgeries or [])
        score += min(surgery_count * 10, 30)

        # Current medications (0-20 points)
        medication_count = len(animal.medications or [])
        score += min(medication_count * 5, 20)

        # Allergies (0-10 points)
        allergy_count = len(animal.allergies or [])
        score += min(allergy_count * 3, 10)

        return min(score, 100)

    def _calculate_environmental_risk(self, animal: Animal) -> float:
        """
        Calculate environmental risk factors

        This is a placeholder - could include:
        - Geographic location (ticks, parasites)
        - Living conditions (indoor/outdoor)
        - Climate factors
        - Exposure to toxins

        Returns:
            Risk score 0-100
        """
        # Base environmental risk
        base_score = 15

        # Outdoor dogs/cats have higher parasite risk
        if animal.activity_level and animal.activity_level.value == 'high':
            base_score += 10

        return min(base_score, 100)

    def _calculate_age_years(self, animal: Animal) -> float:
        """Calculate age in years"""
        today = date.today()
        age_days = (today - animal.birth_date).days
        age_years = age_days / 365.25
        return round(age_years, 1)

    def _generate_recommendations(
        self,
        animal: Animal,
        risk_components: Dict[str, float]
    ) -> List[str]:
        """
        Generate personalized recommendations based on risk assessment

        Args:
            animal: Animal instance
            risk_components: Dictionary of risk scores

        Returns:
            List of recommendation strings
        """
        recommendations = []

        # Weight recommendations
        if risk_components['weight'] > 50:
            weight_status = self.obesity_analyzer.get_weight_status(animal)
            if weight_status == 'obese':
                recommendations.append(
                    "🚨 Obesity risk: Implement weight loss program with veterinary supervision"
                )
            elif weight_status == 'overweight':
                recommendations.append(
                    "⚠️ Overweight: Reduce daily caloric intake by 10-15% and increase exercise"
                )

        # Age recommendations
        if risk_components['age'] > 60:
            recommendations.append(
                "👴 Senior animal: Schedule bi-annual checkups and senior blood panel"
            )

        # Activity recommendations
        if risk_components['lifestyle'] > 50:
            recommendations.append(
                "🏃 Increase daily physical activity to 30-45 minutes"
            )

        # Medical history recommendations
        if risk_components['history'] > 50:
            recommendations.append(
                "🏥 Monitor chronic conditions closely - monthly vet consultations recommended"
            )

        # Genetic recommendations
        if risk_components['genetic'] > 40:
            common_diseases = self.breed_db.get_common_diseases(animal.breed)
            if common_diseases:
                disease_list = ', '.join(common_diseases[:3])
                recommendations.append(
                    f"🧬 Genetic predisposition to: {disease_list}. Regular screenings recommended."
                )

        # General preventive care
        if not recommendations:
            recommendations.append(
                "✅ Maintain current preventive care routine and annual checkups"
            )

        return recommendations

    def get_risk_trend(self, animal: Animal, historical_assessments: List[Dict]) -> Dict:
        """
        Analyze risk trend over time

        Args:
            animal: Animal instance
            historical_assessments: List of previous risk assessments

        Returns:
            Trend analysis
        """
        if not historical_assessments or len(historical_assessments) < 2:
            return {'trend': 'insufficient_data'}

        scores = [a['global_risk_score'] for a in historical_assessments]
        dates = [a['date'] for a in historical_assessments]

        # Simple trend calculation
        recent_avg = np.mean(scores[-3:])
        previous_avg = np.mean(scores[:-3]) if len(scores) > 3 else scores[0]

        change = recent_avg - previous_avg

        if change > 10:
            trend = 'increasing'
        elif change < -10:
            trend = 'decreasing'
        else:
            trend = 'stable'

        return {
            'trend': trend,
            'change': round(change, 1),
            'current_score': scores[-1],
            'previous_score': scores[0] if scores else 0,
            'data_points': len(scores)
        }
