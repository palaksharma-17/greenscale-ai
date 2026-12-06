# backend/app/scheduler.py
import time
import datetime
from sqlalchemy.orm import Session
from codecarbon import OfflineEmissionsTracker  # Robust tracking for offline/academic systems

from backend.app.database import SessionLocal, JobModel
from backend.app.carbon_service import get_grid_carbon, get_system_telemetry

# Safety Threshold Limits for Compute Nodes
MAX_CPU_THRESHOLD = 85.0       # Do not launch jobs if host CPU is thrashing
MIN_RAM_REQUIRED_GB = 2.0      # Prevent Out-Of-Memory system crashes
DATA_GRAVITY_LIMIT_MB = 100.0  # Threshold separating Temporal and Spatial shifting

def run_job_execution(db: Session, job: JobModel, grid_co2: float, shifting: str):
    """
    Simulates actual compute workload, tracks physical motherboard power
    using CodeCarbon, and writes verified auditing logs into PostgreSQL.
    """
    print(f"⚡ Starting Execution: '{job.job_name}' | Mode: {shifting}")
    
    # 1. Update status to active running state
    job.status = "RUNNING"
    job.started_at = datetime.datetime.utcnow()
    job.shifting_type = shifting
    job.grid_zone = "DK-DK1"
    job.grid_co2_at_run = grid_co2
    db.commit()

    # Calculate baseline peak emissions (for carbon savings tracking)
    # Estimating average compute draw of 150W (0.15 kW) if executed during a peak local grid period (e.g., 250 gCO2/kWh)
    estimated_power_kw = 0.15
    baseline_intensity = max(250.0, grid_co2)
    job.baseline_emissions_g = estimated_power_kw * (job.duration_mins / 60.0) * baseline_intensity
    db.commit()

    # 2. Spin up physical hardware tracker
    tracker = OfflineEmissionsTracker(country_iso_code="DNK", log_level="warning")
    tracker.start()

    try:
        # Simulate active compute processing (loops, sorting, files)
        # In a real environment, you'd trigger your actual processing functions here
        simulated_loops = job.duration_mins * 2  # Scaled down loop for demonstration
        for i in range(simulated_loops):
            time.sleep(1) # Simulates active processing intervals
            
    finally:
        # 3. Stop tracker and fetch physical energy used (kWh)
        emissions_data = tracker.stop()
        energy_kwh = float(emissions_data) if emissions_data else (estimated_power_kw * (job.duration_mins / 60.0))

    # 4. Grab host metrics on completion
    system_metrics = get_system_telemetry()

    # 5. Finalize emission math
    actual_emissions = energy_kwh * grid_co2
    savings = max(0.0, job.baseline_emissions_g - actual_emissions)

    # 6. Persist final audit records to Postgres
    job.status = "COMPLETED"
    job.completed_at = datetime.datetime.utcnow()
    job.energy_consumed_kwh = round(energy_kwh, 5)
    job.actual_emissions_g = round(actual_emissions, 2)
    job.carbon_saved_g = round(savings, 2)
    job.avg_cpu_usage_pct = system_metrics["cpu_usage_pct"]
    job.max_ram_usage_mb = system_metrics["ram_used_mb"]
    
    db.commit()
    print(f"✅ Completed: '{job.job_name}' | Saved {job.carbon_saved_g}g CO2!")


def process_pending_queue():
    """
    Main background daemon logic loop. Evaluates user constraints against
    environmental and local host resources.
    """
    db = SessionLocal()
    try:
        # Fetch earliest submitted jobs that are still pending
        pending_jobs = db.query(JobModel).filter(JobModel.status == "PENDING").order_by(JobModel.id.asc()).all()
        if not pending_jobs:
            return

        # Fetch live telemetry once per batch check
        current_grid_co2 = get_grid_carbon("DK-DK1")
        host_status = get_system_telemetry()

        for job in pending_jobs:
            now = datetime.datetime.utcnow()
            time_elapsed_hours = (now - job.created_at).total_seconds() / 3600.0
            
            # Compute remaining SLA window
            remaining_sla_window = job.sla_hours - time_elapsed_hours
            required_execution_hours = job.duration_mins / 60.0

            # Step A: Evaluate Safety Gate (Is CPU/RAM within margins?)
            host_is_safe = (
                host_status["cpu_usage_pct"] < MAX_CPU_THRESHOLD and
                host_status["ram_available_gb"] >= MIN_RAM_REQUIRED_GB
            )
            
            if not host_is_safe:
                print(f"⚠️ Deferring '{job.job_name}': Local compute node resources exhausted.")
                continue

            # Step B: Evaluate SLA Guardrail (Does remaining SLA time match execution duration?)
            is_sla_critical = remaining_sla_window <= required_execution_hours

            if is_sla_critical:
                # Forced execution to protect business deadlines
                run_job_execution(db, job, current_grid_co2, shifting="SLA_GUARDRAIL")
                continue

            # Step C: Evaluate Clean Grid Rule (Is carbon below user threshold?)
            if current_grid_co2 <= job.co2_threshold:
                run_job_execution(db, job, current_grid_co2, shifting="NONE")
                continue

            # Step D: Carbon is High - Evaluate Shifting Strategies
            # Evaluate Data Gravity constraint to dictate shift strategy
            if job.data_size_mb > DATA_GRAVITY_LIMIT_MB:
                # Heavy Data Gravity blocks transfer -> Force local delay (Temporal Shifting)
                print(f"⏱️ Temporally Shifting '{job.job_name}': Grid dirty ({current_grid_co2}g > {job.co2_threshold}g), data too heavy ({job.data_size_mb}MB).")
                job.shifting_type = "TEMPORAL"
                db.commit()
            else:
                # Light Data -> Spatial Shifting is viable
                # For this Denmark demonstration key setup, we simulate shifting to Sweden (SE-SE3)
                sweden_co2 = get_grid_carbon("SE-SE3")
                if sweden_co2 < current_grid_co2 and sweden_co2 <= job.co2_threshold:
                    print(f"🌍 Spatially Shifting '{job.job_name}': Routing compute to SE-SE3 ({sweden_co2}gCO2/kWh).")
                    job.grid_zone = "SE-SE3"
                    run_job_execution(db, job, sweden_co2, shifting="SPATIAL")
                else:
                    print(f"⏱️ Temporally Shifting '{job.job_name}': Grid dirty globally. Waiting for green window.")
                    job.shifting_type = "TEMPORAL"
                    db.commit()

    finally:
        db.close()


def run_scheduler_daemon():
    print("🤖 GreenScale AI Decision Scheduler Daemon Active and Polling...")
    while True:
        try:
            process_pending_queue()
        except Exception as e:
            print(f"❌ Error in scheduler daemon execution: {e}")
        time.sleep(5)  # Poll the PostgreSQL queue every 5 seconds

if __name__ == "__main__":
    run_scheduler_daemon()
