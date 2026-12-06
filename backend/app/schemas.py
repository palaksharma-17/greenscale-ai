from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class WorkloadCreate(BaseModel):
    """
    Data required when creating a new workload.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the workload"
    )

    cpu_required: float = Field(
        ...,
        gt=0,
        description="CPU resources required by the workload"
    )

    memory_required: float = Field(
        ...,
        gt=0,
        description="Memory required by the workload in GB"
    )

    duration: float = Field(
        ...,
        gt=0,
        description="Expected workload duration in hours"
    )

    priority: str = Field(
        default="medium",
        description="Workload priority"
    )

    # Carbon-aware scheduling fields

    sla_hours: Optional[float] = Field(
        default=None,
        gt=0,
        description="Maximum allowable scheduling delay in hours"
    )

    co2_threshold: Optional[float] = Field(
        default=None,
        ge=0,
        description="Maximum preferred carbon intensity in gCO2/kWh"
    )

    data_size_mb: float = Field(
        default=0.0,
        ge=0,
        description="Workload data size in MB"
    )

    grid_zone: str = Field(
        default="IN-NO",
        max_length=50,
        description="Electricity grid zone"
    )

    shifting_type: str = Field(
        default="NONE",
        max_length=50,
        description="Temporal or spatial workload shifting strategy"
    )


class WorkloadResponse(BaseModel):
    """
    Workload information returned by the API.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str

    cpu_required: float
    memory_required: float
    duration: float
    priority: str
    status: str

    created_at: datetime

    # Scheduling information

    sla_hours: Optional[float] = None
    co2_threshold: Optional[float] = None
    data_size_mb: float

    grid_zone: str
    shifting_type: str

    # Optimization results

    selected_provider: Optional[str] = None
    green_score: Optional[float] = None
    carbon_score: Optional[float] = None
    cost_score: Optional[float] = None
    latency_score: Optional[float] = None

    # Execution / monitoring information

    avg_cpu_usage_pct: Optional[float] = None
    max_ram_usage_mb: Optional[float] = None

    energy_consumed_kwh: Optional[float] = None

    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    grid_co2_at_run: Optional[float] = None
    baseline_emissions_g: Optional[float] = None
    actual_emissions_g: Optional[float] = None
    carbon_saved_g: Optional[float] = None