"""CRUD operations for Spy Cat Agency models"""

from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models import SpyCat, Mission, Target
from app.schemas import (
    SpyCatCreate,
    SpyCatUpdate,
    MissionCreate,
    TargetUpdate,
)


# ============================================================================
# Spy Cat CRUD Operations
# ============================================================================


def create_spy_cat(*, session: Session, spy_cat_in: SpyCatCreate) -> SpyCat:
    """Create a new spy cat in the database"""
    db_obj = SpyCat(**spy_cat_in.model_dump())
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def get_spy_cat_by_id(
    *, session: Session, cat_id: int, with_relations: bool = False
) -> Optional[SpyCat]:
    """Get a spy cat by ID, optionally with missions"""
    query = session.query(SpyCat)
    if with_relations:
        query = query.options(joinedload(SpyCat.missions))
    return query.filter(SpyCat.id == cat_id).first()


def get_spy_cats(*, session: Session, skip: int = 0, limit: int = 100) -> List[SpyCat]:
    """Get all spy cats with pagination"""
    return session.query(SpyCat).offset(skip).limit(limit).all()


def update_spy_cat(
    *, session: Session, db_spy_cat: SpyCat, spy_cat_in: SpyCatUpdate
) -> SpyCat:
    """Update a spy cat's salary"""
    db_spy_cat.salary = spy_cat_in.salary
    session.add(db_spy_cat)
    session.commit()
    session.refresh(db_spy_cat)
    return db_spy_cat


def delete_spy_cat(*, session: Session, db_spy_cat: SpyCat) -> None:
    """
    Delete a spy cat from the database.
    Note: Missions will have cat_id set to NULL due to SET NULL constraint.
    """
    session.delete(db_spy_cat)
    session.commit()


def has_active_missions(*, session: Session, cat_id: int) -> bool:
    """Check if a spy cat has any incomplete (active) missions"""
    active_mission = (
        session.query(Mission)
        .filter(Mission.cat_id == cat_id, not Mission.is_complete)
        .first()
    )
    return active_mission is not None


# ============================================================================
# Mission CRUD Operations
# ============================================================================


def create_mission(*, session: Session, mission_in: MissionCreate) -> Mission:
    """Create a new mission with targets"""
    # Create mission
    db_mission = Mission()
    session.add(db_mission)
    session.flush()  # Get the mission ID

    # Create targets
    for target_data in mission_in.targets:
        db_target = Target(mission_id=db_mission.id, **target_data.model_dump())
        session.add(db_target)

    session.commit()
    session.refresh(db_mission)
    return db_mission


def get_mission_by_id(
    *, session: Session, mission_id: int, with_relations: bool = True
) -> Optional[Mission]:
    """Get a mission by ID, with targets and cat details by default"""
    query = session.query(Mission)
    if with_relations:
        query = query.options(joinedload(Mission.targets), joinedload(Mission.cat))
    return query.filter(Mission.id == mission_id).first()


def get_missions(
    *, session: Session, skip: int = 0, limit: int = 100, with_relations: bool = True
) -> List[Mission]:
    """Get all missions with pagination, with targets by default"""
    query = session.query(Mission)
    if with_relations:
        query = query.options(joinedload(Mission.targets), joinedload(Mission.cat))
    return query.offset(skip).limit(limit).all()


def delete_mission(*, session: Session, db_mission: Mission) -> None:
    """
    Delete a mission from the database.
    Note: Should be validated that mission is not assigned to a cat before calling this.
    """
    session.delete(db_mission)
    session.commit()


def can_delete_mission(*, db_mission: Mission) -> bool:
    """Check if a mission can be deleted (not assigned to a cat)"""
    return db_mission.cat_id is None


def assign_cat_to_mission(
    *, session: Session, db_mission: Mission, cat_id: int
) -> Mission:
    """Assign a cat to a mission"""
    db_mission.cat_id = cat_id
    session.add(db_mission)
    session.commit()
    session.refresh(db_mission)
    return db_mission


def get_active_mission_by_cat_id(*, session: Session, cat_id: int) -> Optional[Mission]:
    """Get active (incomplete) mission for a specific cat"""
    return (
        session.query(Mission)
        .filter(Mission.cat_id == cat_id, not Mission.is_complete)
        .first()
    )


def get_missions_by_cat_id(
    *, session: Session, cat_id: int, include_complete: bool = True
) -> List[Mission]:
    """Get all missions for a specific cat"""
    query = session.query(Mission).filter(Mission.cat_id == cat_id)
    if not include_complete:
        query = query.filter(not Mission.is_complete)
    return query.all()


def can_assign_cat_to_mission(*, session: Session, cat_id: int) -> bool:
    """Check if a cat can be assigned to a mission (no active missions)"""
    active_mission = get_active_mission_by_cat_id(session=session, cat_id=cat_id)
    return active_mission is None


# ============================================================================
# Target CRUD Operations
# ============================================================================


def get_target_by_id(
    *, session: Session, target_id: int, with_relations: bool = False
) -> Optional[Target]:
    """Get a target by ID, optionally with mission details"""
    query = session.query(Target)
    if with_relations:
        query = query.options(joinedload(Target.mission))
    return query.filter(Target.id == target_id).first()


def can_update_target_notes(*, db_target: Target) -> bool:
    """Check if target notes can be updated (target and mission not complete)"""
    return not db_target.is_complete and not db_target.mission.is_complete


def update_target(
    *, session: Session, db_target: Target, target_in: TargetUpdate
) -> Target:
    """
    Update a target's notes and/or completion status.
    Notes: Should be validated that notes can be updated (not frozen) before calling this.
    """
    if target_in.notes is not None:
        db_target.notes = target_in.notes

    if target_in.is_complete is not None:
        db_target.is_complete = target_in.is_complete

    session.add(db_target)
    session.commit()
    session.refresh(db_target)
    return db_target


def get_mission_targets(*, session: Session, mission_id: int) -> List[Target]:
    """Get all targets for a specific mission"""
    return session.query(Target).filter(Target.mission_id == mission_id).all()


def check_all_targets_complete(*, session: Session, mission_id: int) -> bool:
    """Check if all targets in a mission are complete"""
    targets = session.query(Target).filter(Target.mission_id == mission_id).all()
    return all(target.is_complete for target in targets)


def mark_mission_complete(*, session: Session, db_mission: Mission) -> Mission:
    """Mark a mission as complete"""
    db_mission.is_complete = True
    session.add(db_mission)
    session.commit()
    session.refresh(db_mission)
    return db_mission


def unassign_cat_from_mission(*, session: Session, db_mission: Mission) -> Mission:
    """Remove cat assignment from a mission"""
    db_mission.cat_id = None
    session.add(db_mission)
    session.commit()
    session.refresh(db_mission)
    return db_mission


def get_unassigned_missions(
    *, session: Session, skip: int = 0, limit: int = 100
) -> List[Mission]:
    """Get all missions that are not assigned to any cat"""
    return (
        session.query(Mission)
        .options(joinedload(Mission.targets))
        .filter(Mission.cat_id.is_(None))
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_available_spy_cats(*, session: Session) -> List[SpyCat]:
    """Get all spy cats that don't have an active mission"""
    # Get all cats with no active missions
    subquery = session.query(Mission.cat_id).filter(not Mission.is_complete).subquery()

    return session.query(SpyCat).filter(~SpyCat.id.in_(subquery)).all()


def count_spy_cats(*, session: Session) -> int:
    """Count total number of spy cats"""
    return session.query(SpyCat).count()


def count_missions(
    *, session: Session, only_complete: bool = False, only_incomplete: bool = False
) -> int:
    """Count missions with optional filters"""
    query = session.query(Mission)
    if only_complete:
        query = query.filter(Mission.is_complete)
    elif only_incomplete:
        query = query.filter(not Mission.is_complete)
    return query.count()


def count_targets(*, session: Session, mission_id: Optional[int] = None) -> int:
    """Count targets, optionally filtered by mission"""
    query = session.query(Target)
    if mission_id is not None:
        query = query.filter(Target.mission_id == mission_id)
    return query.count()
