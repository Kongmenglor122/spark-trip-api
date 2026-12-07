from fastapi import APIRouter, Depends, HTTPException, Response
from uuid import UUID
from app import schemas
from app.auth import get_current_driver
from app.models import Trip
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db
from datetime import datetime, timezone
from decimal import Decimal

router = APIRouter(prefix="/trip", tags=["Trips"])

@router.post("", status_code=201, response_model=schemas.TripResponse)
def create_trip(payload: schemas.TripStart, driver_id: str = Depends(get_current_driver), db: Session = Depends(get_db),) -> Trip:
    trip = Trip(
        driver_id=UUID(driver_id),
        **payload.model_dump(),
    )

    db.add(trip)
    db.commit()
    db.refresh(trip)

    return trip

@router.patch("/{trip_id}/stop", response_model=schemas.TripResponse)
def stop_trip(trip_id: UUID, driver_id: str = Depends(get_current_driver), db: Session = Depends(get_db)) -> Trip:
    statement = (select(Trip).where(Trip.id == trip_id, Trip.driver_id == UUID(driver_id)).with_for_update())

    trip = db.scalar(statement)

    if trip is None: 
        raise HTTPException(status_code=404, detail="Trip not found.")
    if trip.ended_at is not None:
        raise HTTPException(status_code=409, detail="Trip is already stopped.")

    stopped_at = datetime.now(timezone.utc)

    if stopped_at < trip.started_at:
        raise HTTPException(status_code=409, detail="Trip start time is in the future.")

    trip.ended_at = stopped_at
    trip.updated_at = stopped_at

    db.commit()
    db.refresh(trip)

    return trip

@router.get("/all", response_model=list[schemas.TripResponse])
def get_all_trips(
    trip_completed: bool | None = None,
    driver_id: str = Depends(get_current_driver),
    db: Session = Depends(get_db),sort_order: schemas.SortOrder = "desc"
):
    statement = select(Trip).where(Trip.driver_id ==UUID(driver_id))

    if (trip_completed is True):
        statement = statement.where(Trip.ended_at.is_not(None))

    if (trip_completed is False):
        statement = statement.where(Trip.ended_at.is_(None))

    if sort_order == "asc":
        statement = statement.order_by(Trip.created_at.asc())
    else:
        statement = statement.order_by(Trip.created_at.desc())

    
    return db.scalars(statement).all()

@router.patch("/{trip_id}/update", response_model=schemas.TripResponse)
def update_trip(trip_id: UUID, payload: schemas.TripUpdatee, driver_id: str = Depends(get_current_driver),
    db: Session = Depends(get_db),) -> Trip:

    statement = (
        select(Trip)
        .where(Trip.id == trip_id, Trip.driver_id == UUID(driver_id))
        .with_for_update()
    )

    trip = db.scalar(statement)

    if trip is None: 
        raise HTTPException(status_code=404, detail="Trip not found.")

    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in updates.items():
        setattr(trip, field, value)

    if db.is_modified(trip):
        trip.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(trip)

    return trip

@router.delete("/{trip_id}", status_code=204)
def delete_trip(
    trip_id: UUID,
    driver_id: str = Depends(get_current_driver),
    db: Session = Depends(get_db),
) -> Response:
    statement = (
        select(Trip).where(Trip.id == trip_id, Trip.driver_id == UUID(driver_id)).with_for_update()
    )

    trip = db.scalar(statement)

    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found.")

    db.delete(trip)
    db.commit()

    return Response(status_code=204)

@router.get("/summary", response_model=schemas.TripSummary)
def get_trip_summary(driver_id: str = Depends(get_current_driver), db: Session = Depends(get_db)) -> schemas.TripSummary:
    statement = select(func.coalesce(func.sum(Trip.estimated_pay), Decimal("0.00"))).where(Trip.driver_id == UUID(driver_id))

    total = db.execute(statement).scalar_one()

    return schemas.TripSummary(total_estimated_pay=total)

@router.get("/{trip_id}/hours", response_model=schemas.TripHours)
def get_trip_hours(trip_id: UUID, driver_id: str = Depends(get_current_driver), db: Session = Depends(get_db)) -> schemas.TripHours:
    statement = select(Trip).where(Trip.id == trip_id, Trip.driver_id == UUID(driver_id))

    trip = db.scalar(statement)

    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found.")

    if trip.ended_at is None:
        raise HTTPException(status_code=409, detail="Trip is still ongoing.")

    duration = trip.ended_at - trip.started_at
    total_hours = Decimal(duration.total_seconds() / 3600).quantize(Decimal("0.01"))

    return schemas.TripHours(total_hours=total_hours)
