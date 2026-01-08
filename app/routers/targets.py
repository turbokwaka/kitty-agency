from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import TargetUpdate, TargetResponse

from app import crud

router = APIRouter(prefix="/targets", tags=["Targets"])

SessionDep = Annotated[Session, Depends(get_db)]


@router.get(
    "/{target_id}",
    response_model=TargetResponse,
    summary="Get a single target",
    responses={
        200: {"description": "Target retrieved successfully"},
        404: {"description": "Target not found"},
    },
)
def get_target(target_id: int, db: SessionDep):
    """
    Retrieve a single target by ID.

    - **target_id**: ID of the target to retrieve
    """
    return crud.get_target_by_id(session=db, target_id=target_id)


@router.patch(
    "/{target_id}",
    response_model=TargetResponse,
    summary="Update a target",
    responses={
        200: {"description": "Target updated successfully"},
        400: {"description": "Cannot update notes (target or mission is complete)"},
        404: {"description": "Target not found"},
    },
)
def update_target(target_id: int, target_update: TargetUpdate, db: SessionDep):
    """
    Update a target's notes and/or mark it as complete.

    - **target_id**: ID of the target to update
    - **notes**: Updated notes (optional) - Cannot be updated if target or mission is complete
    - **is_complete**: Mark target as complete (optional)

    When all targets in a mission are marked complete, the mission is automatically marked as complete.
    """
    db_target = crud.get_target_by_id(
        session=db, target_id=target_id, with_relations=True
    )
    if not db_target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target with id {target_id} not found",
        )

    if target_update.notes is not None:
        if not crud.can_update_target_notes(db_target=db_target):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot update notes: target or mission is already complete",
            )

    updated_target = crud.update_target(
        session=db, db_target=db_target, target_in=target_update
    )

    if updated_target.is_complete:
        if crud.check_all_targets_complete(
            session=db, mission_id=updated_target.mission_id
        ):
            crud.mark_mission_complete(session=db, db_mission=updated_target.mission)

    db.refresh(updated_target)
    return updated_target
