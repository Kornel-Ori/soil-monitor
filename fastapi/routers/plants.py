
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser
from database import get_db
from schemas import PlantCreate, PlantResponse, PlantUpdate


router = APIRouter(prefix="/plants", tags=["Plants"])


@router.get("/", response_model=list[PlantResponse])
async def get_all_plants(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Plant).where(
            models.Plant.user_id == current_user.id
        )
    )
    return result.scalars().all()


@router.get("/{plant_id}", response_model=PlantResponse)
async def get_plant(
    plant_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Plant).where(
            models.Plant.id == plant_id,
            models.Plant.user_id == current_user.id
        )
    )
    plant = result.scalar_one_or_none()

    if plant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    return plant


@router.post(
    "/",
    response_model=PlantResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_new_plant(
    plant: PlantCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    plant_data = plant.model_dump()
    plant_data["user_id"] = current_user.id

    result = models.Plant(**plant_data)

    db.add(result)
    await db.commit()
    await db.refresh(result)

    return result


@router.patch("/{plant_id}", response_model=PlantResponse)
async def update_existing_plant(
    plant_id: int,
    plant: PlantUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Plant).where(
            models.Plant.id == plant_id,
            models.Plant.user_id == current_user.id
        )
    )
    existing_plant = result.scalar_one_or_none()

    if existing_plant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    for key, value in plant.model_dump(exclude_unset=True).items():
        setattr(existing_plant, key, value)

    await db.commit()
    await db.refresh(existing_plant)

    return existing_plant


@router.delete(
    "/{plant_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_existing_plant(
    plant_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Plant).where(
            models.Plant.id == plant_id,
            models.Plant.user_id == current_user.id
        )
    )
    plant = result.scalar_one_or_none()

    if plant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    await db.delete(plant)
    await db.commit()

    return None
