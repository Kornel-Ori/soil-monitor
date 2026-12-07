from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from database import get_db
from schemas import ReadingCreate, ReadingResponse, ReadingUpdate


router = APIRouter(tags=["Readings"])


@router.get("/readings/", response_model=list[ReadingResponse])
async def get_all_readings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Reading))
    return result.scalars().all()


@router.get(
    "/plants/{plant_id}/readings",
    response_model=list[ReadingResponse]
)
async def get_plant_readings(
    plant_id: int,
    db: AsyncSession = Depends(get_db)
):
    plant = await db.get(models.Plant, plant_id)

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
    db: AsyncSession = Depends(get_db)
):
    result = await db.get(models.Reading, reading_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    return result


@router.post(
    "/readings/",
    response_model=ReadingResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_new_reading(
    reading: ReadingCreate,
    db: AsyncSession = Depends(get_db)
):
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
    db: AsyncSession = Depends(get_db)
):
    result = await db.get(models.Reading, reading_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    for key, value in reading.model_dump(exclude_unset=True).items():
        setattr(result, key, value)

    await db.commit()
    await db.refresh(result)

    return result


@router.delete(
    "/readings/{reading_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_existing_reading(
    reading_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.get(models.Reading, reading_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reading not found"
        )

    await db.delete(result)
    await db.commit()

    return None