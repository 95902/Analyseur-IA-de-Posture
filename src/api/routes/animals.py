"""
Animal management routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...core.models import User, Animal
from ...core.schemas import AnimalCreate, AnimalUpdate, AnimalResponse
from ...auth.jwt_handler import get_current_user
from ...animals.profile_manager import AnimalProfileManager
from ...animals.breed_database import BreedDatabase

router = APIRouter()


@router.post("/", response_model=AnimalResponse, status_code=status.HTTP_201_CREATED)
def create_animal(
    animal_data: AnimalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new animal profile"""
    breed_db = BreedDatabase()
    manager = AnimalProfileManager(db, breed_db)

    animal = manager.create_animal(current_user.id, animal_data)

    return AnimalResponse(
        **animal.__dict__,
        age_years=manager.calculate_age(animal),
        is_senior=manager.is_senior(animal)
    )


@router.get("/", response_model=List[AnimalResponse])
def list_my_animals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all animals for current user"""
    breed_db = BreedDatabase()
    manager = AnimalProfileManager(db, breed_db)

    animals = manager.get_user_animals(current_user.id)

    return [
        AnimalResponse(
            **animal.__dict__,
            age_years=manager.calculate_age(animal),
            is_senior=manager.is_senior(animal)
        )
        for animal in animals
    ]


@router.get("/{animal_id}", response_model=AnimalResponse)
def get_animal(
    animal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get animal by ID"""
    breed_db = BreedDatabase()
    manager = AnimalProfileManager(db, breed_db)

    animal = manager.get_animal(animal_id)

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")

    if animal.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return AnimalResponse(
        **animal.__dict__,
        age_years=manager.calculate_age(animal),
        is_senior=manager.is_senior(animal)
    )


@router.put("/{animal_id}", response_model=AnimalResponse)
def update_animal(
    animal_id: int,
    update_data: AnimalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update animal profile"""
    breed_db = BreedDatabase()
    manager = AnimalProfileManager(db, breed_db)

    animal = manager.get_animal(animal_id)

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")

    if animal.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    updated_animal = manager.update_animal(animal_id, update_data)

    return AnimalResponse(
        **updated_animal.__dict__,
        age_years=manager.calculate_age(updated_animal),
        is_senior=manager.is_senior(updated_animal)
    )


@router.delete("/{animal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_animal(
    animal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete animal profile"""
    breed_db = BreedDatabase()
    manager = AnimalProfileManager(db, breed_db)

    animal = manager.get_animal(animal_id)

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")

    if animal.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    manager.delete_animal(animal_id)

    return None
