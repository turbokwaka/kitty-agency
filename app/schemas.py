from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class SpyCatBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=100, description="Name of the spy cat"
    )
    years_of_experience: int = Field(..., ge=0, description="Years of experience")
    breed: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Breed of the cat (validated against TheCatAPI)",
    )
    salary: float = Field(..., gt=0, description="Salary of the spy cat")


class SpyCatCreate(SpyCatBase):
    pass


class SpyCatUpdate(BaseModel):
    salary: float = Field(..., gt=0, description="Updated salary")


class SpyCatResponse(SpyCatBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TargetBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=200, description="Name of the target"
    )
    country: str = Field(
        ..., min_length=1, max_length=100, description="Country of the target"
    )
    notes: Optional[str] = Field(None, description="Notes about the target")


class TargetCreate(TargetBase):
    pass


class TargetUpdate(BaseModel):
    notes: Optional[str] = Field(None, description="Updated notes")
    is_complete: Optional[bool] = Field(None, description="Mark target as complete")


class TargetResponse(TargetBase):
    id: int
    mission_id: int
    is_complete: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MissionCreate(BaseModel):
    targets: List[TargetCreate] = Field(
        ...,
        min_length=1,
        max_length=3,
        description="List of targets for the mission (1-3 targets)",
    )

    @field_validator("targets")
    @classmethod
    def validate_targets_count(cls, v):
        if not (1 <= len(v) <= 3):
            raise ValueError("Mission must have between 1 and 3 targets")
        return v


class MissionAssignCat(BaseModel):
    cat_id: int = Field(..., description="ID of the cat to assign to the mission")


class MissionResponse(BaseModel):
    id: int
    cat_id: Optional[int]
    is_complete: bool
    created_at: datetime
    updated_at: datetime
    targets: List[TargetResponse] = []
    cat: Optional[SpyCatResponse] = None

    class Config:
        from_attributes = True


class MissionListResponse(BaseModel):
    id: int
    cat_id: Optional[int]
    is_complete: bool
    created_at: datetime
    updated_at: datetime
    targets: List[TargetResponse] = []

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
