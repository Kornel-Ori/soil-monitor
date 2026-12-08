from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser
from database import get_db
from schemas import NodeCreate, NodeResponse


router = APIRouter(prefix="/nodes", tags=["Nodes"])


@router.get("/", response_model=list[NodeResponse])
async def get_all_nodes(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Node)
        .join(models.Plant)
        .where(models.Plant.user_id == current_user.id)
    )
    return result.scalars().all()


@router.get("/{node_id}", response_model=NodeResponse)
async def get_node(
    node_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Node)
        .join(models.Plant)
        .where(
            models.Node.id == node_id,
            models.Plant.user_id == current_user.id
        )
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    return node


@router.post(
    "/",
    response_model=NodeResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_new_node(
    node: NodeCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    plant_result = await db.execute(
        select(models.Plant).where(
            models.Plant.id == node.plant_id,
            models.Plant.user_id == current_user.id
        )
    )
    plant = plant_result.scalar_one_or_none()

    if plant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    result = models.Node(**node.model_dump())

    db.add(result)
    await db.commit()
    await db.refresh(result)

    return result


@router.patch("/{node_id}", response_model=NodeResponse)
async def update_existing_node(
    node_id: int,
    node: NodeCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Node)
        .join(models.Plant)
        .where(
            models.Node.id == node_id,
            models.Plant.user_id == current_user.id
        )
    )
    existing_node = result.scalar_one_or_none()

    if existing_node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    if node.plant_id != existing_node.plant_id:
        plant_result = await db.execute(
            select(models.Plant).where(
                models.Plant.id == node.plant_id,
                models.Plant.user_id == current_user.id
            )
        )
        plant = plant_result.scalar_one_or_none()

        if plant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plant not found"
            )

    for key, value in node.model_dump(exclude_unset=True).items():
        setattr(existing_node, key, value)

    await db.commit()
    await db.refresh(existing_node)

    return existing_node


@router.delete(
    "/{node_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_existing_node(
    node_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Node)
        .join(models.Plant)
        .where(
            models.Node.id == node_id,
            models.Plant.user_id == current_user.id
        )
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    await db.delete(node)
    await db.commit()

    return None