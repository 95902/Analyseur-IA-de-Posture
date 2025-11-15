"""
Health history management - veterinary visits, diagnostics, treatments
"""

from datetime import date, datetime
from typing import List, Optional, Dict
from sqlalchemy.orm import Session

from ..core.models import HealthRecord, Animal
from ..core.schemas import HealthRecordCreate


class HealthHistoryManager:
    """
    Manager for animal health history
    """

    def __init__(self, db: Session):
        """
        Initialize health history manager

        Args:
            db: Database session
        """
        self.db = db

    def create_record(self, record_data: HealthRecordCreate) -> HealthRecord:
        """
        Create new health record

        Args:
            record_data: Health record data

        Returns:
            Created health record
        """
        record = HealthRecord(**record_data.model_dump())

        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        return record

    def get_animal_records(
        self,
        animal_id: int,
        record_type: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[HealthRecord]:
        """
        Get health records for an animal

        Args:
            animal_id: Animal ID
            record_type: Optional filter by type
            limit: Optional limit number of records

        Returns:
            List of health records
        """
        query = self.db.query(HealthRecord).filter(
            HealthRecord.animal_id == animal_id
        )

        if record_type:
            query = query.filter(HealthRecord.record_type == record_type)

        query = query.order_by(HealthRecord.record_date.desc())

        if limit:
            query = query.limit(limit)

        return query.all()

    def get_recent_visits(self, animal_id: int, days: int = 365) -> List[HealthRecord]:
        """
        Get recent veterinary visits

        Args:
            animal_id: Animal ID
            days: Number of days to look back

        Returns:
            List of recent visits
        """
        cutoff_date = date.today()
        from datetime import timedelta
        cutoff_date = cutoff_date - timedelta(days=days)

        return self.db.query(HealthRecord).filter(
            HealthRecord.animal_id == animal_id,
            HealthRecord.record_type == 'visit',
            HealthRecord.record_date >= cutoff_date
        ).order_by(HealthRecord.record_date.desc()).all()

    def get_vaccination_history(self, animal_id: int) -> List[HealthRecord]:
        """
        Get vaccination history

        Args:
            animal_id: Animal ID

        Returns:
            List of vaccination records
        """
        return self.get_animal_records(animal_id, record_type='vaccination')

    def get_surgery_history(self, animal_id: int) -> List[HealthRecord]:
        """
        Get surgery history

        Args:
            animal_id: Animal ID

        Returns:
            List of surgery records
        """
        return self.get_animal_records(animal_id, record_type='surgery')

    def get_chronic_conditions(self, animal_id: int) -> List[str]:
        """
        Extract chronic conditions from health records

        Args:
            animal_id: Animal ID

        Returns:
            List of chronic condition names
        """
        animal = self.db.query(Animal).filter(Animal.id == animal_id).first()

        if not animal:
            return []

        return animal.chronic_conditions or []

    def count_visits_last_year(self, animal_id: int) -> int:
        """
        Count number of vet visits in last 12 months

        Args:
            animal_id: Animal ID

        Returns:
            Number of visits
        """
        recent_visits = self.get_recent_visits(animal_id, days=365)
        return len(recent_visits)

    def get_latest_weight(self, animal_id: int) -> Optional[float]:
        """
        Get latest recorded weight from health records

        Args:
            animal_id: Animal ID

        Returns:
            Latest weight in kg or None
        """
        records = self.db.query(HealthRecord).filter(
            HealthRecord.animal_id == animal_id,
            HealthRecord.weight_kg.isnot(None)
        ).order_by(HealthRecord.record_date.desc()).first()

        if records:
            return records.weight_kg

        return None

    def get_weight_trend(self, animal_id: int, months: int = 6) -> List[Dict]:
        """
        Get weight trend over time

        Args:
            animal_id: Animal ID
            months: Number of months to look back

        Returns:
            List of weight measurements with dates
        """
        from datetime import timedelta
        cutoff_date = date.today() - timedelta(days=months * 30)

        records = self.db.query(HealthRecord).filter(
            HealthRecord.animal_id == animal_id,
            HealthRecord.weight_kg.isnot(None),
            HealthRecord.record_date >= cutoff_date
        ).order_by(HealthRecord.record_date).all()

        return [
            {
                'date': record.record_date.isoformat(),
                'weight_kg': record.weight_kg
            }
            for record in records
        ]

    def has_recent_checkup(self, animal_id: int, months: int = 12) -> bool:
        """
        Check if animal had checkup in last N months

        Args:
            animal_id: Animal ID
            months: Number of months

        Returns:
            True if recent checkup exists
        """
        from datetime import timedelta
        cutoff_date = date.today() - timedelta(days=months * 30)

        count = self.db.query(HealthRecord).filter(
            HealthRecord.animal_id == animal_id,
            HealthRecord.record_type.in_(['visit', 'checkup']),
            HealthRecord.record_date >= cutoff_date
        ).count()

        return count > 0
