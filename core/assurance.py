from datetime import datetime, timezone
import hashlib

def build_control_record(control, period, sample_size, design, operating, observations, exceptions, rationale, reviewer):
    if not period.strip(): raise ValueError("Testing period is required.")
    if not rationale.strip(): raise ValueError("Auditor rationale is required.")
    if sample_size < 0: raise ValueError("Sample size cannot be negative.")
    payload = "|".join([str(control.get("control_id")), period, observations, exceptions, rationale])
    return {
      "record_id": hashlib.sha256(payload.encode()).hexdigest()[:12].upper(),
      "created_at_utc": datetime.now(timezone.utc).isoformat(),
      "control_id": str(control.get("control_id","")), "control_name": str(control.get("control_name","")),
      "domain": str(control.get("domain","")), "testing_period":period, "sample_size":int(sample_size),
      "design_effectiveness":design, "operating_effectiveness":operating,
      "observations":observations, "exceptions":exceptions, "rationale":rationale, "reviewer":reviewer,
      "status":"Pending independent review", "human_validation_required":True
    }
