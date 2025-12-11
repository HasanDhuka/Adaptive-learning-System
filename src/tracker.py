from typing import List, Dict


class PerformanceTracker:
    def __init__(self):
        self.records: List[Dict] = []
        self.transitions: List[Dict] = []

    def record(self, difficulty: str, correct: bool, time_taken: float):
        self.records.append(
            {"difficulty": difficulty, "correct": correct, "time": time_taken}
        )

    def log_transition(self, prev: str, nxt: str):
        self.transitions.append({"from": prev, "to": nxt})

    def total(self) -> int:
        return len(self.records)

    def accuracy(self) -> float:
        if not self.records:
            return 0.0
        return sum(1 for r in self.records if r["correct"]) / len(self.records)

    def average_time(self) -> float:
        if not self.records:
            return 0.0
        return sum(r["time"] for r in self.records) / len(self.records)

    def recent(self, n: int) -> List[Dict]:
        if n <= 0:
            return []
        return self.records[-n:]

    def summary(self) -> Dict:
        return {
            "total": self.total(),
            "accuracy": self.accuracy(),
            "avg_time": self.average_time(),
            "transitions": list(self.transitions),
        }

