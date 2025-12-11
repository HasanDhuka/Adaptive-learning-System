# Math Adventures — AI-Powered Adaptive Learning Prototype

Minimal, modular prototype for adaptive math practice (ages 5–10). It generates puzzles, tracks correctness and time, and automatically adjusts difficulty via a transparent rule-based engine. Provides both CLI and Streamlit UI.

## Features

- Three levels: `Easy`, `Medium`, `Hard`
- Dynamic puzzle generation (addition, subtraction, multiplication, division)
- Performance tracking: correctness + response time
- Rule-based adaptive engine using recent results (last 3)
- Session summary: total, accuracy, average time, transitions, next recommended level
- Interactive CLI and a polished Streamlit UI with light/dark mode, toasts, and live metrics

## Quick Start

```bash
python -m pip install -r requirements.txt
# CLI
python src\main.py
# Demo CLI
python src\main.py --demo --rounds 12
# Streamlit UI
python -m streamlit run src\streamlit_app.py
```

## Project Structure

```
math-adaptive-prototype/
├─ README.md
├─ requirements.txt
├─ src/
│  ├─ main.py
│  ├─ puzzle_generator.py
│  ├─ tracker.py
│  ├─ adaptive_engine.py
│  └─ streamlit_app.py
└─ TECHNICAL_NOTE.md
```

## Adaptive Logic (Rule-Based)

- Consider last 3 results
- Increase difficulty if at least 2 correct and average time under threshold (`Easy: 6s`, `Medium: 8s`, `Hard: 10s`)
- Decrease difficulty if 0–1 correct and average time above threshold (`Easy: 12s`, `Medium: 14s`, `Hard: 16s`)
- Otherwise maintain current level

Core: `src\adaptive_engine.py:11`

## Streamlit UI Highlights

- Sidebar: learner name, rounds, initial difficulty, dark mode, start/reset/demo
- Puzzle card with large question text
- Toast feedback and banner for correctness and time
- Progress bar and metrics (puzzles, accuracy, average time)
- Transitions table and summary including next recommended level

## Publish to GitHub

```bash
git init
git add .
git commit -m "Adaptive math learning prototype"
git remote add origin <YOUR_PUBLIC_REPO_URL>
git branch -M main
git push -u origin main
```

## Notes

- This prototype uses rule-based logic for transparency and simplicity. The approach can be swapped for a lightweight ML model later using the same tracker data.

