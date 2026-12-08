from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser
from database import get_db
from schemas import ReadingCreate, ReadingResponse, ReadingUpdate


router = APIRouter(tags=["Readings"])


@router.get("/readings/", response_model=list[ReadingResponse])
async def get_all_readings(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(models.Plant.user_id == current_user.id)
    )
    return result.scalars().all()


@router.get(
    "/plants/{plant_id}/readings",
    response_model=list[ReadingResponse]
)
async def get_plant_readings(
    plant_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    plant_result = await db.execute(
        select(models.Plant).where(
            models.Plant.id == plant_id,
            models.Plant.user_id == current_user.id
        )
    )
    plant = plant_result.scalar_one_or_none()

    if plant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .where(models.Node.plant_id == plant_id)
        .order_by(models.Reading.recorded_at.desc())
    )

    return result.scalars().all()


@router.get("/readings/{reading_id}", response_model=ReadingResponse)
async def get_reading(
    reading_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(
            models.Reading.id == reading_id,
            models.Plant.user_id == current_user.id
        )
    )
    reading = result.scalar_one_or_none()

    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    return reading


@router.post(
    "/readings/",
    response_model=ReadingResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_new_reading(
    reading: ReadingCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    node_result = await db.execute(
        select(models.Node)
        .join(models.Plant)
        .where(
            models.Node.id == reading.node_id,
            models.Plant.user_id == current_user.id
        )
    )
    node = node_result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    result = models.Reading(**reading.model_dump())

    db.add(result)
    await db.commit()
    await db.refresh(result)

    return result


@router.patch(
    "/readings/{reading_id}",
    response_model=ReadingResponse
)
async def update_existing_reading(
    reading_id: int,
    reading: ReadingUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(
            models.Reading.id == reading_id,
            models.Plant.user_id == current_user.id
        )
    )
    existing_reading = result.scalar_one_or_none()

    if existing_reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    for key, value in reading.model_dump(exclude_unset=True).items():
        setattr(existing_reading, key, value)

    await db.commit()
    await db.refresh(existing_reading)

    return existing_reading


@router.delete(
    "/readings/{reading_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_existing_reading(
    reading_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(
            models.Reading.id == reading_id,
            models.Plant.user_id == current_user.id
        )
    )
    reading = result.scalar_one_or_none()

    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    await db.delete(reading)
    await db.commit()

    return None