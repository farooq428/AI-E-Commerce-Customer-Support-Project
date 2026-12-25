from collections import deque
from dataclasses import dataclass
from threading import Lock
from typing import Any


@dataclass
class RequestSample:
    request_id: str
    model_version: str
    status_code: int
    latency_ms: float
    drift_score: float = 0.0


class Telemetry:
    """In-memory bounded operational samples for demo alerts and drift evidence."""
    def __init__(self, max_samples: int = 2000):
        self._samples: deque[RequestSample] = deque(maxlen=max_samples)
        self._lock = Lock()
        self.alerts: list[dict[str, Any]] = []

    def record(self, sample: RequestSample) -> None:
        with self._lock:
            self._samples.append(sample)

    def samples(self) -> list[RequestSample]:
        with self._lock:
            return list(self._samples)

    def reset(self) -> None:
        with self._lock:
            self._samples.clear()
            self.alerts.clear()

    @staticmethod
    def percentile(values: list[float], percentile: float) -> float:
        if not values:
            return 0.0
        ordered = sorted(values)
        index = min(len(ordered) - 1, max(0, int((percentile / 100) * len(ordered) + 0.999999) - 1))
        return ordered[index]

    def report(self, error_threshold: float = 0.05, p95_threshold_ms: float = 8000, drift_threshold: float = 0.35) -> dict[str, Any]:
        rows = self.samples()
        if not rows:
            return {"sample_count": 0, "error_rate": 0.0, "p95_latency_ms": 0.0, "drift_score": 0.0, "alerts": []}
        errors = sum(1 for row in rows if row.status_code >= 400)
        latencies = [row.latency_ms for row in rows]
        drift = sum(row.drift_score for row in rows) / len(rows)
        conditions = [
            (errors / len(rows) > error_threshold, "error_rate", errors / len(rows), error_threshold),
            (self.percentile(latencies, 95) > p95_threshold_ms, "p95_latency_ms", self.percentile(latencies, 95), p95_threshold_ms),
            (drift > drift_threshold, "input_drift", drift, drift_threshold),
        ]
        alerts = [{"severity": "warning", "metric": name, "observed": round(value, 4), "threshold": threshold, "message": f"{name} breached threshold"} for breached, name, value, threshold in conditions if breached]
        with self._lock:
            self.alerts = alerts
        return {"sample_count": len(rows), "error_count": errors, "error_rate": round(errors / len(rows), 4), "p95_latency_ms": round(self.percentile(latencies, 95), 3), "drift_score": round(drift, 4), "alerts": alerts}


telemetry = Telemetry()
