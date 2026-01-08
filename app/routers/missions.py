from typing import Annotated, List
from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    MissionCreate,
    MissionResponse,
    MissionListResponse,
    MissionAssignCat,
    MessageResponse,
)
from app import crud

router = APIRouter(prefix="/missions", tags=["Missions"])

SessionDep = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=MissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new mission with targets",
    responses={
        201: {"description": "Mission created successfully"},
        400: {"description": "Validation error (e.g., invalid number of targets)"},
    },
)
def create_mission(mission: MissionCreate, db: SessionDep):
    """
    Create a new mission along with its targets in a single request.

    - **targets**: List of 1-3 targets for the mission
        - Each target must have: name, country, and optional notes

    The mission is created without an assigned cat (cat_id is null).
    Use the assign cat endpoint to assign a cat later.
    """
    return crud.create_mission(session=db, mission_in=mission)


@router.get(
    "",
    response_model=List[MissionListResponse],
    summary="List all missions",
    responses={200: {"description": "List of missions retrieved successfully"}},
)
def list_missions(
    db: SessionDep,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        100, ge=1, le=100, description="Maximum number of records to return"
    ),
):
    """
    Retrieve a list of all missions with their targets.

    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100, max: 100)
    """
    return crud.get_missions(session=db, skip=skip, limit=limit)


@router.get(
    "/{mission_id}",
    response_model=MissionResponse,
    summary="Get a single mission",
    responses={
        200: {"description": "Mission retrieved successfully"},
        404: {"description": "Mission not found"},
    },
)
def get_mission(mission_id: int, db: SessionDep):
    """
    Retrieve a single mission by ID with all its targets and assigned cat details.

    - **mission_id**: ID of the mission to retrieve
    """
    return crud.get_mission_by_id(session=db, mission_id=mission_id)


@router.delete(
    "/{mission_id}",
    response_model=MessageResponse,
    summary="Delete a mission",
    responses={
        200: {"description": "Mission deleted successfully"},
        400: {"description": "Cannot delete mission assigned to a cat"},
        404: {"description": "Mission not found"},
    },
)
def delete_mission(mission_id: int, db: SessionDep):
    """
    Delete a mission from the system.

    - **mission_id**: ID of the mission to delete

    Note: A mission cannot be deleted if it is already assigned to a cat.
    """
    db_mission = crud.get_mission_by_id(session=db, mission_id=mission_id)
    crud.delete_mission(session=db, db_mission=db_mission)
    return {"message": f"Mission with id {mission_id} has been deleted", "detail": None}


@router.patch(
    "/{mission_id}/assign",
    response_model=MissionResponse,
    summary="Assign a cat to a mission",
    responses={
        200: {"description": "Cat assigned to mission successfully"},
        400: {"description": "Cat already has an active mission"},
        404: {"description": "Mission or cat not found"},
    },
)
def assign_cat_to_mission(
    mission_id: int, assignment: MissionAssignCat, db: SessionDep
):
    """
    Assign a spy cat to a mission.

    - **mission_id**: ID of the mission
    - **cat_id**: ID of the cat to assign

    Note: A cat can only have one active mission at a time.
    """
    db_mission = crud.get_mission_by_id(session=db, mission_id=mission_id)
    if not db_mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found",
        )

    db_cat = crud.get_spy_cat_by_id(session=db, cat_id=assignment.cat_id)
    if not db_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spy cat with id {assignment.cat_id} not found",
        )

    if not crud.can_assign_cat_to_mission(session=db, cat_id=assignment.cat_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Spy cat with id {assignment.cat_id} already has an active mission",
        )

    return crud.assign_cat_to_mission(
        session=db, db_mission=db_mission, cat_id=assignment.cat_id
    )
