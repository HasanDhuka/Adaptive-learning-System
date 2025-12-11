# Technical Note — Math Adventures Adaptive Prototype

## Architecture Overview

```mermaid
flowchart TD
    UI[CLI / Streamlit UI] --> PG[Puzzle Generator]
    UI --> TR[Performance Tracker]
    TR --> AE[Adaptive Engine]
    PG --> UI
    AE --> UI
    subgraph Session
    UI
    end
```

Modules
- `puzzle_generator.py`: creates problems by difficulty and operation
- `tracker.py`: records per-puzzle `difficulty`, `correct`, `time` and transitions; exposes summary stats
- `adaptive_engine.py`: computes next difficulty using recent results
- `main.py`: CLI that orchestrates puzzles, timing, and summary
- `streamlit_app.py`: UI/UX with sidebar controls, live metrics, theme toggle, and toasts

## Flow

1. Choose name and initial difficulty
2. Generate a puzzle for current difficulty
3. Capture answer and time (`perf_counter` start → submit)
4. Record to tracker
5. Adaptive engine inspects last 3 results; decides next difficulty
6. Repeat until rounds complete
7. Show summary: accuracy, average time, transitions, next recommended level

## Adaptive Logic (Rule-Based)

- Use last 3 results (rolling window)
- Promote if `correct >= 2` and `avg_time <= INC_THRESH[level]`
- Demote if `correct == 0` OR (`correct <= 1` and `avg_time >= DEC_THRESH[level]`)
- Else retain current level

Thresholds
- Increase thresholds: `Easy: 6s`, `Medium: 8s`, `Hard: 10s`
- Decrease thresholds: `Easy: 12s`, `Medium: 14s`, `Hard: 16s`

Rationale
- Balances accuracy and fluency (time)
- Window-based decisions reduce noise and oscillation
- Transparent, explainable rules appropriate for early learners and a minimal prototype

## Key Metrics

- `Accuracy`: correct / total
- `Average time`: mean of per-puzzle durations
- `Transitions`: list of `(from -> to)` difficulty changes
- `Next recommended level`: final `current` after adaptation

## Data Collection Plan

- Store per-problem tuples: `(timestamp, learner, difficulty, operation, operands, correct, time)`
- Aggregate to analyze mastery curves and response-time distributions
- Use for tuning thresholds or as features for lightweight models

## Handling Noisy Performance

- Rolling window of recent results
- Consider median time (future enhancement) to reduce outlier influence
- Require multi-signal agreement before demotion/promotion (already encoded via correctness + time)

## Rule-Based vs ML

- Rule-Based
  - Pros: simple, explainable, zero training, fast iteration
  - Cons: limited personalization, thresholds need manual tuning
- ML (e.g., logistic regression, decision tree, bandit-style update)
  - Pros: adapts to patterns and learner-specific signals; can optimize difficulty selection
  - Cons: requires data collection, validation, monitoring; risk of overfitting or instability without guardrails

## Scaling Beyond Math

- Replace `puzzle_generator` with domain-specific item generation
- Use the same tracker schema to capture correctness/time
- Retain adaptive decision layer with domain-appropriate signals and thresholds

## Why This Approach

- Meets assignment goals with clarity and minimal complexity
- Keeps logic modular so ML can be plugged in later
- UI provides immediate feedback and a clean summary without distracting visuals

