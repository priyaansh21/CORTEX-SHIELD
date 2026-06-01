
import uuid
import time
from .types import SupportSignal

class SignalIngestionService:
    """
    3.1 SIGNAL INGESTION MODULE (Observe)
    Purpose: Collect raw operational signals without interpretation.
    """
    def __init__(self):
        self.signal_buffer = []

    def ingest(self, raw_data: dict) -> SupportSignal:
        # Normalization Logic
        signal = SupportSignal(
            ticket_id=raw_data.get("ticket_id", f"SIG-{uuid.uuid4().hex[:8].upper()}"),
            merchant_id=raw_data.get("merchant_id", "UNKNOWN"),
            issue_type=raw_data.get("issue_type", "GENERIC_ERROR"),
            migration_stage=raw_data.get("migration_stage", "UNKNOWN"),
            error_pattern=raw_data.get("error_pattern", "NONE"),
            severity=raw_data.get("severity", "LOW"),
            timestamp=time.time(),
            affected_count=raw_data.get("affected_count", 1),
            description=raw_data.get("description", ""),
            raw_payload=raw_data
        )
        self.signal_buffer.append(signal)
        return signal
