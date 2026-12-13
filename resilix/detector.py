from sklearn.ensemble import IsolationForest


class LatencyDetector:
    """Fit once per session. Ignore failed requests during calibration."""
    def __init__(self):
        self.samples = []
        self.model = None

    def observe(self, rows):
        features = [r["ms"] for r in rows]
        if any(r["code"] != 200 for r in rows):
            return "HTTP failure"
        if self.model is None:
            self.samples.append(features)
            if len(self.samples) < 12:
                return f"Learning {len(self.samples)}/12"
            self.model = IsolationForest(n_estimators=48, contamination=.1,
                                         random_state=42).fit(self.samples)
        return "Unusual latency" if self.model.predict([features])[0] == -1 else "Typical latency"
