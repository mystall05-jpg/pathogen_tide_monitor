import math
from datetime import datetime
from statistics import mean, stdev

class Invention:
    def __init__(self):
        self.history: list[dict] = []

    def ingest_sequencing_data(self, data: dict) -> dict:
        """Ingest timestamped wastewater/clinical viral load samples and compute summary statistics."""
        if not isinstance(data, dict):
            return {"status": "error", "result": "invalid input type"}
        samples = data.get("samples")
        timestamp = data.get("timestamp")
        if not isinstance(samples, list) or not samples:
            return {"status": "error", "result": "no samples provided"}
        if not isinstance(timestamp, str) or not timestamp:
            return {"status": "error", "result": "invalid timestamp"}
        try:
            ts = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except Exception:
            return {"status": "error", "result": "timestamp parse error"}

        loads = [
            float(s["viral_load"])
            for s in samples
            if isinstance(s, dict) and isinstance(s.get("viral_load"), (int, float)) and s["viral_load"] >= 0
        ]
        if not loads:
            return {"status": "error", "result": "no valid viral loads"}

        avg_load = round(mean(loads), 4)
        spread = round(stdev(loads), 4) if len(loads) > 1 else 0.0
        summary = {
            "timestamp": ts.isoformat(),
            "sample_count": len(loads),
            "average_viral_load": avg_load,
            "std_viral_load": spread,
            "max_viral_load": max(loads),
            "min_viral_load": min(loads),
        }
        self.history.append(summary)
        return {"status": "ok", "result": summary}

    def predict_outbreak_cluster(self, query: dict) -> dict:
        """Evaluate regional outbreak risk against ingested viral load history and threshold."""
        if not isinstance(query, dict):
            return {"status": "error", "result": "invalid input"}
        region = query.get("region")
        threshold = query.get("viral_load_threshold")
        if not isinstance(region, str) or not region:
            return {"status": "error", "result": "invalid region"}
        if not isinstance(threshold, (int, float)) or threshold < 0:
            return {"status": "error", "result": "invalid threshold"}

        if not self.history:
            risk = False
            avg = 0.0
            ts = None
        else:
            recent = self.history[-1]
            avg = recent.get("average_viral_load", 0.0)
            risk = avg >= threshold
            ts = recent["timestamp"]

        return {
            "status": "ok",
            "result": {
                "region": region,
                "threshold": threshold,
                "observed_avg": avg,
                "risk": risk,
                "based_on_timestamp": ts,
            },
        }

    def estimate_reproduction_metrics(self, series: list[float], serial_interval_days: float = 5.0) -> dict:
        """Compute exponential growth rate r, doubling time, and effective reproduction number Rt."""
        clean = [float(x) for x in series if isinstance(x, (int, float)) and x > 0]
        if len(clean) < 2 or serial_interval_days <= 0:
            return {"status": "error", "result": "insufficient positive series data"}

        log_ratios = [math.log(b / a) for a, b in zip(clean, clean[1:])]
        growth_r = sum(log_ratios) / len(log_ratios)
        rt = math.exp(growth_r * serial_interval_days)
        doubling_days = round(math.log(2.0) / growth_r, 2) if growth_r > 1e-6 else None

        return {
            "status": "ok",
            "result": {
                "growth_rate_r": round(growth_r, 4),
                "effective_rt": round(rt, 4),
                "doubling_time_days": doubling_days,
                "epidemic_expanding": rt > 1.0,
            },
        }

    def generate_public_alert(self, alert_info: dict) -> dict:
        """Generate structured public health advisory payload for validated severity levels."""
        if not isinstance(alert_info, dict):
            return {"status": "error", "result": "invalid input"}
        region = alert_info.get("region")
        severity = alert_info.get("severity")
        if not isinstance(region, str) or not region:
            return {"status": "error", "result": "invalid region"}
        if severity not in ("low", "medium", "high"):
            return {"status": "error", "result": "invalid severity"}

        timestamp = datetime.utcnow().isoformat() + "Z"
        return {
            "status": "ok",
            "result": {
                "region": region,
                "severity": severity,
                "timestamp": timestamp,
                "message": f"ALERT [{severity.upper()}] in {region} at {timestamp}: Please follow public health guidelines.",
            },
        }
