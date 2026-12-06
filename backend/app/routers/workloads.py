from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Workload
from backend.app.schemas import WorkloadCreate, WorkloadResponse


router = APIRouter(
    prefix="/workloads",
    tags=["Workloads"]
)


@router.post(
    "/",
    response_model=WorkloadResponse
)
def create_workload(
    workload_data: WorkloadCreate,
    db: Session = Depends(get_db)
):
    """
    Create and store a new GreenScale workload.
    """

    workload = Workload(
        name=workload_data.name,
        cpu_required=workload_data.cpu_required,
        memory_required=workload_data.memory_required,
        duration=workload_data.duration,
        priority=workload_data.priority,

        sla_hours=workload_data.sla_hours,
        co2_threshold=workload_data.co2_threshold,
        data_size_mb=workload_data.data_size_mb,

        grid_zone=workload_data.grid_zone,
        shifting_type=workload_data.shifting_type,

        status="pending"
    )

    db.add(workload)
    db.commit()
    db.refresh(workload)

    return workload


@router.get(
    "/",
    response_model=list[WorkloadResponse]
)
def get_workloads(
    db: Session = Depends(get_db)
):
    """
    Return all workloads, newest first.
    """

    workloads = (
        db.query(Workload)
        .order_by(Workload.id.desc())
        .all()
    )

    return workloads


@router.get(
    "/{workload_id}",
    response_model=WorkloadResponse
)
def get_workload(
    workload_id: int,
    db: Session = Depends(get_db)
):
    """
    Return a single workload by ID.
    """

    workload = (
        db.query(Workload)
        .filter(Workload.id == workload_id)
        .first()
    )

    if workload is None:
        raise HTTPException(
            status_code=404,
            detail="Workload not found"
        )

    return workload