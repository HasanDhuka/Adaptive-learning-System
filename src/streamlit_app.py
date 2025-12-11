import time
import random
import streamlit as st
from puzzle_generator import generate_puzzle, DIFFICULTIES
from tracker import PerformanceTracker
from adaptive_engine import next_difficulty
from adaptive_engine import next_difficulty_custom
import pandas as pd
import altair as alt


st.set_page_config(page_title="Math Adventures", page_icon="🧮", layout="centered")


def _init_state():
    if "name" not in st.session_state:
        st.session_state.name = ""
    if "rounds" not in st.session_state:
        st.session_state.rounds = 10
    if "current" not in st.session_state:
        st.session_state.current = "Medium"
    if "tracker" not in st.session_state:
        st.session_state.tracker = PerformanceTracker()
    if "idx" not in st.session_state:
        st.session_state.idx = 0
    if "puzzle" not in st.session_state:
        st.session_state.puzzle = None
    if "start_time" not in st.session_state:
        st.session_state.start_time = None
    if "completed" not in st.session_state:
        st.session_state.completed = False
    if "theme" not in st.session_state:
        st.session_state.theme = "Light"
    if "last_feedback" not in st.session_state:
        st.session_state.last_feedback = None
    if "level" not in st.session_state:
        st.session_state.level = st.session_state.get("current", "Medium")
    if "answer" in st.session_state:
        del st.session_state["answer"]
    if "tuning_enabled" not in st.session_state:
        st.session_state.tuning_enabled = False
    if "inc_thresh" not in st.session_state:
        st.session_state.inc_thresh = {"Easy": 6.0, "Medium": 8.0, "Hard": 10.0}
    if "dec_thresh" not in st.session_state:
        st.session_state.dec_thresh = {"Easy": 12.0, "Medium": 14.0, "Hard": 16.0}


def _css():
    theme = st.session_state.get("theme", "Light")
    if theme == "Dark":
        bg = "#0d1117"
        card_bg = "#161b22"
        pill_bg = "#263238"
        pill_fg = "#e3f2fd"
        text = "#e6edf3"
        ok = "#81c995"
        bad = "#f28b82"
    else:
        bg = "#f5f7fb"
        card_bg = "#ffffff"
        pill_bg = "#eef3ff"
        pill_fg = "#3949ab"
        text = "#111827"
        ok = "#1b5e20"
        bad = "#b71c1c"
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {bg}; color: {text}; }}
        .title {{font-size: 2.2rem; font-weight: 700; background: linear-gradient(90deg,#5a62ff,#00c2ff); -webkit-background-clip: text; background-clip: text; color: transparent;}}
        .card {{padding: 1rem; border-radius: 12px; background: {card_bg}; box-shadow: 0 6px 18px rgba(0,0,0,0.08);}}
        .pill {{display: inline-block; padding: 6px 12px; border-radius: 999px; background: {pill_bg}; color: {pill_fg}; font-weight: 600;}}
        .question {{font-size: 1.8rem; font-weight: 600; color: {text};}}
        .ok {{color: {ok}}}
        .bad {{color: {bad}}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _new_puzzle():
    st.session_state.puzzle = generate_puzzle(st.session_state.level)
    st.session_state.start_time = time.perf_counter()


def _start_session():
    st.session_state.tracker = PerformanceTracker()
    st.session_state.idx = 0
    st.session_state.completed = False
    st.session_state.level = st.session_state.get("current", st.session_state.level)
    _new_puzzle()


def _reset_session():
    st.session_state.tracker = PerformanceTracker()
    st.session_state.idx = 0
    st.session_state.completed = False
    st.session_state.level = st.session_state.get("current", st.session_state.level)
    _start_session()


def _simulate_demo():
    random.seed(42)
    st.session_state.tracker = PerformanceTracker()
    st.session_state.idx = 0
    st.session_state.completed = False
    level = "Medium"
    for _ in range(st.session_state.rounds):
        t = _simulate_time(level)
        c = _simulate_correct(level)
        st.session_state.tracker.record(level, c, t)
        recent = st.session_state.tracker.recent(3)
        nxt = next_difficulty(level, recent)
        if nxt != level:
            st.session_state.tracker.log_transition(level, nxt)
        level = nxt
        st.session_state.idx += 1
    st.session_state.level = level
    st.session_state.completed = True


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


_init_state()
_css()

with st.sidebar:
    st.header("Settings")
    st.text_input("Learner name", value=st.session_state.name, key="name")
    st.number_input("Rounds", min_value=3, max_value=50, value=st.session_state.rounds, step=1, key="rounds")
    st.selectbox("Initial difficulty", DIFFICULTIES, index=DIFFICULTIES.index(st.session_state.current), key="current")
    st.checkbox("Dark mode", value=(st.session_state.theme == "Dark"), key="dark_mode")
    st.session_state.theme = "Dark" if st.session_state.dark_mode else "Light"
    st.divider()
    st.checkbox("Advanced tuning", key="tuning_enabled")
    if st.session_state.tuning_enabled:
        st.caption("Adjust adaptive thresholds (seconds)")
        c1, c2 = st.columns(2)
        with c1:
            st.number_input("Easy promote <=", min_value=1.0, max_value=20.0, step=0.5, key="inc_easy", value=st.session_state.inc_thresh["Easy"])
            st.number_input("Medium promote <=", min_value=1.0, max_value=20.0, step=0.5, key="inc_med", value=st.session_state.inc_thresh["Medium"])
            st.number_input("Hard promote <=", min_value=1.0, max_value=20.0, step=0.5, key="inc_hard", value=st.session_state.inc_thresh["Hard"])
        with c2:
            st.number_input("Easy demote >=", min_value=1.0, max_value=30.0, step=0.5, key="dec_easy", value=st.session_state.dec_thresh["Easy"])
            st.number_input("Medium demote >=", min_value=1.0, max_value=30.0, step=0.5, key="dec_med", value=st.session_state.dec_thresh["Medium"])
            st.number_input("Hard demote >=", min_value=1.0, max_value=30.0, step=0.5, key="dec_hard", value=st.session_state.dec_thresh["Hard"])
        st.session_state.inc_thresh = {
            "Easy": st.session_state.inc_easy,
            "Medium": st.session_state.inc_med,
            "Hard": st.session_state.inc_hard,
        }
        st.session_state.dec_thresh = {
            "Easy": st.session_state.dec_easy,
            "Medium": st.session_state.dec_med,
            "Hard": st.session_state.dec_hard,
        }
    col_a, col_b = st.columns(2)
    if col_a.button("Start Session", use_container_width=True):
        _start_session()
    if col_b.button("Run Demo", use_container_width=True):
        _simulate_demo()
    st.button("Reset", on_click=_reset_session, use_container_width=True)

st.markdown('<div class="title">Math Adventures</div>', unsafe_allow_html=True)

# Feedback banner from last submission
if st.session_state.get("last_feedback"):
    fb = st.session_state.last_feedback
    if fb.get("correct"):
        st.success(f"Correct ({fb.get('time', 0.0):.2f}s)")
    else:
        st.error(f"Incorrect ({fb.get('time', 0.0):.2f}s)")

if not st.session_state.puzzle and not st.session_state.completed:
    st.info("Set options and click Start Session or Run Demo.")

if st.session_state.puzzle and not st.session_state.completed:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(f'<span class="pill">{st.session_state.level}</span>', unsafe_allow_html=True)
    st.markdown(f'<div class="question">{st.session_state.puzzle["question"]}</div>', unsafe_allow_html=True)
    with st.form(key="answer_form"):
        ans = st.text_input("Your answer", key=f"answer_{st.session_state.idx}")
        submit = st.form_submit_button("Submit")
    if submit:
        end = time.perf_counter()
        try:
            user_val = int(ans)
        except Exception:
            user_val = None
        correct = user_val == st.session_state.puzzle["answer"]
        t = end - (st.session_state.start_time or end)
        st.session_state.tracker.record(st.session_state.level, bool(correct), t)
        st.session_state.last_feedback = {"correct": bool(correct), "time": t}
        msg = (
            f"Correct ({t:.2f}s)"
            if correct
            else f"Incorrect — correct answer: {st.session_state.puzzle['answer']} ({t:.2f}s)"
        )
        try:
            st.toast(msg, icon="✅" if correct else "❌")
        except Exception:
            st.info(msg)
        recent = st.session_state.tracker.recent(3)
        if st.session_state.tuning_enabled:
            nxt = next_difficulty_custom(
                st.session_state.level, recent, st.session_state.inc_thresh, st.session_state.dec_thresh
            )
        else:
            nxt = next_difficulty(st.session_state.level, recent)
        if nxt != st.session_state.level:
            st.session_state.tracker.log_transition(st.session_state.level, nxt)
        st.session_state.level = nxt
        st.session_state.idx += 1
        if st.session_state.idx >= st.session_state.rounds:
            st.session_state.completed = True
        else:
            _new_puzzle()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

s = st.session_state.tracker.summary()

if st.session_state.idx and not st.session_state.completed:
    prog = st.session_state.idx / max(1, st.session_state.rounds)
    st.progress(min(1.0, prog))

col1, col2, col3 = st.columns(3)
col1.metric("Puzzles", s.get("total", 0))
col2.metric("Accuracy", f"{s.get('accuracy', 0.0)*100:.0f}%")
col3.metric("Avg Time", f"{s.get('avg_time', 0.0):.1f}s")

# Trend charts
if st.session_state.tracker.records:
    df = pd.DataFrame(st.session_state.tracker.records)
    df["round"] = range(1, len(df) + 1)
    acc_df = df.copy()
    acc_df["acc"] = acc_df["correct"].astype(int)
    acc_df["running_acc"] = acc_df["acc"].cumsum() / acc_df["round"]
    chart_acc = (
        alt.Chart(acc_df)
        .mark_line(point=True)
        .encode(x="round", y=alt.Y("running_acc", title="Running Accuracy"), tooltip=["round", "running_acc"])
        .properties(height=180)
    )
    chart_time = (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(x="round", y=alt.Y("time", title="Time (s)"), color=alt.Color("difficulty", legend=None), tooltip=["round", "time", "difficulty"])
        .properties(height=180)
    )
    st.subheader("Performance Trends")
    st.altair_chart(chart_acc, use_container_width=True)
    st.altair_chart(chart_time, use_container_width=True)

if s.get("transitions"):
    st.subheader("Transitions")
    st.dataframe(s["transitions"])

if st.session_state.completed:
    st.success("Session complete")
    st.subheader("Summary")
    st.write(f"Next recommended: {st.session_state.level}")
    st.write(f"Total puzzles: {s['total']}")
    st.write(f"Accuracy: {s['accuracy']*100:.1f}%")
    st.write(f"Average time: {s['avg_time']:.2f}s")
    if st.session_state.tracker.records:
        df = pd.DataFrame(st.session_state.tracker.records)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download records (CSV)", csv, file_name="session_records.csv", mime="text/csv")
    if st.session_state.tracker.transitions:
        df2 = pd.DataFrame(st.session_state.tracker.transitions)
        csv2 = df2.to_csv(index=False).encode("utf-8")
        st.download_button("Download transitions (CSV)", csv2, file_name="transitions.csv", mime="text/csv")
