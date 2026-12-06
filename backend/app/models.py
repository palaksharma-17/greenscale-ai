from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime

from backend.app.database import Base


class Workload(Base):
    __tablename__ = "workloads"

    # ---------------------------------------------------------
    # Basic workload information
    # ---------------------------------------------------------

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    cpu_required = Column(
        Float,
        nullable=False
    )

    memory_required = Column(
        Float,
        nullable=False
    )

    duration = Column(
        Float,
        nullable=False
    )

    priority = Column(
        String(20),
        nullable=False,
        default="medium"
    )

    status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # ---------------------------------------------------------
    # Carbon-aware scheduling information
    # ---------------------------------------------------------

    sla_hours = Column(
        Float,
        nullable=True
    )

    co2_threshold = Column(
        Float,
        nullable=True
    )

    data_size_mb = Column(
        Float,
        default=0.0,
        nullable=False
    )

    grid_zone = Column(
        String(50),
        default="IN-NO",
        nullable=False
    )

    shifting_type = Column(
        String(50),
        default="NONE",
        nullable=False
    )

    # ---------------------------------------------------------
    # Optimization results
    # ---------------------------------------------------------

    selected_provider = Column(
        String(50),
        nullable=True
    )

    green_score = Column(
        Float,
        nullable=True
    )

    carbon_score = Column(
        Float,
        nullable=True
    )

    cost_score = Column(
        Float,
        nullable=True
    )

    latency_score = Column(
        Float,
        nullable=True
    )

    # ---------------------------------------------------------
    # Execution / monitoring information
    # ---------------------------------------------------------

    avg_cpu_usage_pct = Column(
        Float,
        nullable=True
    )

    max_ram_usage_mb = Column(
        Float,
        nullable=True
    )

    energy_consumed_kwh = Column(
        Float,
        nullable=True
    )

    started_at = Column(
        DateTime,
        nullable=True
    )

    completed_at = Column(
        DateTime,
        nullable=True
    )

    grid_co2_at_run = Column(
        Float,
        nullable=True
    )

    baseline_emissions_g = Column(
        Float,
        nullable=True
    )

    actual_emissions_g = Column(
        Float,
        nullable=True
    )

    carbon_saved_g = Column(
        Float,
        default=0.0,
        nullable=False
    )

# ---------------------------------------------------------
# User authentication information
# Stored in PostgreSQL: greenscale_db
# ---------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    full_name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    
