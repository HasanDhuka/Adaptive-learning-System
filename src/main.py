import argparse
import sys
import time
import random
from typing import Optional

from puzzle_generator import generate_puzzle, DIFFICULTIES
from tracker import PerformanceTracker
from adaptive_engine import next_difficulty


def choose_initial() -> str:
    print("Choose initial difficulty: Easy / Medium / Hard")
    while True:
        val = input("> ").strip().title()
        if val in DIFFICULTIES:
            return val
        print("Enter Easy, Medium, or Hard")


def run_interactive(rounds: int):
    name = input("Enter your name: ").strip() or "Learner"
    current = choose_initial()
    tracker = PerformanceTracker()
    print(f"Hello, {name}. Type 'q' to quit.")
    for i in range(rounds):
        p = generate_puzzle(current)
        start = time.perf_counter()
        ans = input(p["question"]).strip()
        if ans.lower() == "q":
            break
        end = time.perf_counter()
        try:
            user_val = int(ans)
        except ValueError:
            user_val = None
        correct = user_val == p["answer"]
        t = end - start
        tracker.record(current, bool(correct), t)
        recent = tracker.recent(3)
        nxt = next_difficulty(current, recent)
        if nxt != current:
            tracker.log_transition(current, nxt)
        current = nxt
        print(f"{'Correct' if correct else 'Incorrect'} ({t:.2f}s). Next: {current}")
    show_summary(tracker, current)


def run_demo(rounds: int, seed: Optional[int] = 42):
    if seed is not None:
        random.seed(seed)
    name = "Demo"
    current = "Medium"
    tracker = PerformanceTracker()
    for _ in range(rounds):
        p = generate_puzzle(current)
        simulated_time = _simulate_time(current)
        simulated_correct = _simulate_correct(current)
        tracker.record(current, simulated_correct, simulated_time)
        recent = tracker.recent(3)
        nxt = next_difficulty(current, recent)
        if nxt != current:
            tracker.log_transition(current, nxt)
        current = nxt
    show_summary(tracker, current, name)


def _simulate_time(difficulty: str) -> float:
    if difficulty == "Easy":
        return random.uniform(2.0, 8.0)
    if difficulty == "Medium":
        return random.uniform(3.0, 12.0)
    return random.uniform(4.0, 16.0)


def _simulate_correct(difficulty: str) -> bool:
    if difficulty == "Easy":
        return random.random() < 0.85
    if difficulty == "Medium":
        return random.random() < 0.7
    return random.random() < 0.5


def show_summary(tracker: PerformanceTracker, current: str, name: Optional[str] = None):
    s = tracker.summary()
    if name:
        print(f"\nSession for {name}")
    print(f"Total puzzles: {s['total']}")
    print(f"Accuracy: {s['accuracy']*100:.1f}%")
    print(f"Average time: {s['avg_time']:.2f}s")
    print("Difficulty transitions:")
    if s["transitions"]:
        for t in s["transitions"]:
            print(f"  {t['from']} -> {t['to']}")
    else:
        print("  None")
    print(f"Next recommended level: {current}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--rounds", type=int, default=10)
    args = parser.parse_args()
    if args.demo:
        run_demo(args.rounds)
    else:
        run_interactive(args.rounds)


if __name__ == "__main__":
    main()

