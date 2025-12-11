from typing import List, Dict


ORDER = ["Easy", "Medium", "Hard"]


INC_THRESH = {"Easy": 6.0, "Medium": 8.0, "Hard": 10.0}
DEC_THRESH = {"Easy": 12.0, "Medium": 14.0, "Hard": 16.0}


def next_difficulty(current: str, recent_results: List[Dict]) -> str:
    if not recent_results:
        return current
    corrects = sum(1 for r in recent_results if r.get("correct"))
    avg_time = sum(r.get("time", 0.0) for r in recent_results) / len(recent_results)
    if corrects >= 2 and avg_time <= INC_THRESH[current]:
        return _bump(current, 1)
    if corrects == 0 or (corrects <= 1 and avg_time >= DEC_THRESH[current]):
        return _bump(current, -1)
    return current


def _bump(current: str, delta: int) -> str:
    i = ORDER.index(current)
    j = max(0, min(len(ORDER) - 1, i + delta))
    return ORDER[j]


def next_difficulty_custom(
    current: str,
    recent_results: List[Dict],
    inc_thresh: Dict[str, float],
    dec_thresh: Dict[str, float],
) -> str:
    if not recent_results:
        return current
    corrects = sum(1 for r in recent_results if r.get("correct"))
    avg_time = sum(r.get("time", 0.0) for r in recent_results) / len(recent_results)
    if corrects >= 2 and avg_time <= inc_thresh.get(current, INC_THRESH[current]):
        return _bump(current, 1)
    if corrects == 0 or (corrects <= 1 and avg_time >= dec_thresh.get(current, DEC_THRESH[current])):
        return _bump(current, -1)
    return current

