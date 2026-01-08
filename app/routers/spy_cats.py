from typing import Annotated, List
from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SpyCatCreate, SpyCatUpdate, SpyCatResponse, MessageResponse
from app.services import verify_breed

from app import crud

router = APIRouter(prefix="/spy-cats", tags=["Spy Cats"])

SessionDep = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=SpyCatResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new spy cat",
    responses={
        201: {"description": "Spy cat created successfully"},
        400: {"description": "Invalid breed or validation error"},
        503: {"description": "TheCatAPI service unavailable"},
    },
)
async def create_spy_cat(spy_cat: SpyCatCreate, db: SessionDep):
    """
    Create a new spy cat in the system.

    - **name**: Name of the spy cat
    - **years_of_experience**: Years of experience (must be >= 0)
    - **breed**: Breed of the cat (validated against TheCatAPI)
    - **salary**: Salary of the spy cat (must be > 0)
    """
    breed_exists, error_message = await verify_breed(spy_cat.breed)

    if error_message:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=error_message
        )

    if not breed_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid breed: '{spy_cat.breed}' not found in TheCatAPI",
        )

    cat = crud.create_spy_cat(session=db, spy_cat_in=spy_cat)
    return cat


@router.get(
    "",
    response_model=List[SpyCatResponse],
    summary="List all spy cats",
    responses={200: {"description": "List of spy cats retrieved successfully"}},
)
def list_spy_cats(
    db: SessionDep,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        100, ge=1, le=100, description="Maximum number of records to return"
    ),
):
    """
    Retrieve a list of all spy cats with pagination.

    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100, max: 100)
    """
    return crud.get_spy_cats(session=db, skip=skip, limit=limit)


@router.get(
    "/{cat_id}",
    response_model=SpyCatResponse,
    summary="Get a single spy cat",
    responses={
        200: {"description": "Spy cat retrieved successfully"},
        404: {"description": "Spy cat not found"},
    },
)
def get_spy_cat(cat_id: int, db: SessionDep):
    """
    Retrieve a single spy cat by ID.

    - **cat_id**: ID of the spy cat to retrieve
    """
    return crud.get_spy_cat_by_id(session=db, cat_id=cat_id)


@router.patch(
    "/{cat_id}",
    response_model=SpyCatResponse,
    summary="Update spy cat salary",
    responses={
        200: {"description": "Spy cat updated successfully"},
        404: {"description": "Spy cat not found"},
    },
)
def update_spy_cat(cat_id: int, spy_cat_update: SpyCatUpdate, db: SessionDep):
    """
    Update a spy cat's salary.

    - **cat_id**: ID of the spy cat to update
    - **salary**: New salary value (must be > 0)
    """
    db_spy_cat = crud.get_spy_cat_by_id(session=db, cat_id=cat_id)
    return crud.update_spy_cat(
        session=db, db_spy_cat=db_spy_cat, spy_cat_in=spy_cat_update
    )


@router.delete(
    "/{cat_id}",
    response_model=MessageResponse,
    summary="Delete a spy cat",
    responses={
        200: {"description": "Spy cat deleted successfully"},
        404: {"description": "Spy cat not found"},
    },
)
def delete_spy_cat(cat_id: int, db: SessionDep):
    """
    Remove a spy cat from the system.

    - **cat_id**: ID of the spy cat to delete
    """
    db_spy_cat = crud.get_spy_cat_by_id(session=db, cat_id=cat_id)
    if not db_spy_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spy cat with id {cat_id} not found",
        )
    crud.delete_spy_cat(session=db, db_spy_cat=db_spy_cat)
    return {"message": f"Spy cat with id {cat_id} has been deleted", "detail": None}
