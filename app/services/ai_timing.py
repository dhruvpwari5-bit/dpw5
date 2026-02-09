from dataclasses import dataclass
from datetime import datetime
from typing import List


@dataclass
class Detection:
    kart_number: str
    timestamp: datetime
    confidence: float
    frame_id: int


class TimingEngine:
    def __init__(self):
        self.last_seen = {}

    def suppress_duplicates(self, detections: List[Detection], min_gap_ms: int = 3000) -> List[Detection]:
        filtered = []
        for detection in detections:
            last = self.last_seen.get(detection.kart_number)
            if last is None or (detection.timestamp - last).total_seconds() * 1000 > min_gap_ms:
                filtered.append(detection)
                self.last_seen[detection.kart_number] = detection.timestamp
        return filtered

    def score_confidence(self, detection: Detection) -> float:
        return min(1.0, max(0.0, detection.confidence))
