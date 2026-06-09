"""
Mend — Cognitive Training Platform for Young Chess Players
A Streamlit application for mental toughness and cognitive training.

Run with:  streamlit run app.py
"""

import random
import time
from datetime import datetime

import pandas as pd
import streamlit as st

# ----------------------------------------------------------------------------
# PAGE CONFIG & THEME
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Mend — Cognitive Chess Training",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .stApp {
        background: linear-gradient(160deg, #0f1117 0%, #161a23 100%);
    }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3, h4 { color: #f5f7fa !important; font-weight: 700; }
    p, label, span, div { color: #d3d8e0; }
    .mend-hero {
        background: linear-gradient(135deg, #6d5dfc 0%, #00b8d9 100%);
        padding: 1.6rem 2rem; border-radius: 18px; margin-bottom: 1.4rem;
        box-shadow: 0 10px 30px -12px rgba(109,93,252,0.6);
    }
    .mend-hero h1 { color: #ffffff !important; margin: 0; font-size: 2.1rem; }
    .mend-hero p { color: #eef0ff !important; margin: 0.3rem 0 0 0; font-size: 1rem; }
    .mend-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px; padding: 1.2rem 1.4rem; margin-bottom: 1rem;
    }
    .stButton > button {
        border-radius: 12px; font-weight: 600; border: 1px solid rgba(255,255,255,0.12);
        transition: all 0.15s ease-in-out;
    }
    .stButton > button:hover { transform: translateY(-2px); border-color: #6d5dfc; }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px; padding: 1rem;
    }
    .grid-cell button { height: 72px; font-size: 1.4rem !important; }
    .flash-box {
        text-align:center; padding: 2.2rem; border-radius: 18px;
        background: rgba(255,255,255,0.05); font-size: 2.4rem; font-weight: 800;
        letter-spacing: 2px; margin-bottom: 1rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# DIFFICULTY CONFIG
# ----------------------------------------------------------------------------
DIFFICULTIES = ["Beginner", "Intermediate", "Master"]

DIFF_CONFIG = {
    "Focus Grid": {
        "Beginner": {"size": 3, "time": 35},
        "Intermediate": {"size": 4, "time": 30},
        "Master": {"size": 5, "time": 25},
    },
    "Killer Instinct Blaster": {
        "Beginner": {"rounds": 5, "flash": 1.6, "queen_chance": 0.45},
        "Intermediate": {"rounds": 6, "flash": 1.1, "queen_chance": 0.35},
        "Master": {"rounds": 8, "flash": 0.7, "queen_chance": 0.28},
    },
    "Impulse Control Guard": {
        "Beginner": {"target": 70, "window": 12, "speed": 0.05},
        "Intermediate": {"target": 82, "window": 8, "speed": 0.035},
        "Master": {"target": 90, "window": 5, "speed": 0.025},
    },
    "Memory Matrix": {
        "Beginner": {"grid": 3, "length": 3},
        "Intermediate": {"grid": 4, "length": 5},
        "Master": {"grid": 5, "length": 7},
    },
}

GAME_CATEGORY = {
    "Focus Grid": "Concentration",
    "Killer Instinct Blaster": "Reaction",
    "Impulse Control Guard": "Impulse",
    "Memory Matrix": "Memory",
}

# ----------------------------------------------------------------------------
# STATE MANAGEMENT
# ----------------------------------------------------------------------------
def init_state():
    defaults = {
        "account_score": 0,
        "high_scores": {g: 0 for g in DIFF_CONFIG},
        "history": [],  # list of dicts
        "player_name": "Young Champion",
        # Focus Grid
        "fg_active": False,
        "fg_order": [],
        "fg_next": 1,
        "fg_start": 0.0,
        "fg_size": 3,
        "fg_time": 35,
        "fg_clicked": [],
        # Blaster
        "kb_active": False,
        "kb_round": 0,
        "kb_total": 0,
        "kb_flash_time": 0.0,
        "kb_current": "",
        "kb_is_queen": False,
        "kb_reactions": [],
        "kb_flash": 1.5,
        "kb_chance": 0.4,
        "kb_awaiting": False,
        # Impulse
        "ic_active": False,
        "ic_progress": 0.0,
        "ic_target": 80,
        "ic_window": 8,
        "ic_speed": 0.04,
        "ic_penalty": 0,
        "ic_result": None,
        # Memory
        "mm_active": False,
        "mm_grid": 3,
        "mm_seq": [],
        "mm_input": [],
        "mm_show": False,
        "mm_show_start": 0.0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def log_performance(game, score, difficulty):
    entry = {
        "timestamp": datetime.now(),
        "game": game,
        "category": GAME_CATEGORY[game],
        "score": int(score),
        "difficulty": difficulty,
    }
    st.session_state.history.append(entry)
    st.session_state.account_score += int(max(score, 0))
    if score > st.session_state.high_scores[game]:
        st.session_state.high_scores[game] = int(score)


init_state()

# ----------------------------------------------------------------------------
# SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🧠 Mend")
    st.caption("Cognitive training for young chess minds.")
    st.session_state.player_name = st.text_input(
        "Player name", value=st.session_state.player_name
    )
    page = st.radio(
        "Navigate",
        ["🎯 Training Arena", "📊 Parent & Coach Dashboard", "ℹ️ About"],
        label_visibility="collapsed",
    )
    st.divider()
    st.metric("Account Score", f"{st.session_state.account_score:,}")
    st.metric("Sessions Played", len(st.session_state.history))
    if st.button("🔄 Reset Profile", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        init_state()
        st.rerun()

# ----------------------------------------------------------------------------
# HERO
# ----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="mend-hero">
        <h1>Welcome back, {st.session_state.player_name} ♟️</h1>
        <p>Sharpen focus, reaction, impulse control, and memory — one round at a time.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================================
# GAME 1 — FOCUS GRID
# ============================================================================
def render_focus_grid():
    st.subheader("🎯 Focus Grid — Attention & ADHD Training")
    st.write(
        "Click the numbers in **sequential order** (1, 2, 3, …) as fast as you can "
        "before the timer runs out. Larger grids and less time mean tougher focus."
    )
    diff = st.selectbox("Difficulty", DIFFICULTIES, key="fg_diff")
    cfg = DIFF_CONFIG["Focus Grid"][diff]

    c1, c2 = st.columns(2)
    c1.info(f"Grid size: **{cfg['size']} x {cfg['size']}**")
    c2.info(f"Time limit: **{cfg['time']}s**")

    if not st.session_state.fg_active:
        if st.button("▶️ Start Focus Grid", type="primary"):
            size = cfg["size"]
            order = list(range(1, size * size + 1))
            random.shuffle(order)
            st.session_state.fg_active = True
            st.session_state.fg_order = order
            st.session_state.fg_size = size
            st.session_state.fg_time = cfg["time"]
            st.session_state.fg_next = 1
            st.session_state.fg_start = time.time()
            st.session_state.fg_clicked = []
            st.rerun()
        return

    elapsed = time.time() - st.session_state.fg_start
    remaining = st.session_state.fg_time - elapsed
    total = st.session_state.fg_size * st.session_state.fg_size

    if remaining <= 0:
        score = max(0, (st.session_state.fg_next - 1) * 10 - 0)
        st.error(f"⏰ Time's up! You reached number {st.session_state.fg_next - 1}.")
        log_performance("Focus Grid", score, diff)
        st.session_state.fg_active = False
        if st.button("Play again"):
            st.rerun()
        return

    st.progress(min(1.0, elapsed / st.session_state.fg_time))
    st.markdown(f"### ⏳ {remaining:0.1f}s left  •  Find: **{st.session_state.fg_next}**")

    size = st.session_state.fg_size
    idx = 0
    for r in range(size):
        cols = st.columns(size)
        for c in range(size):
            num = st.session_state.fg_order[idx]
            done = num in st.session_state.fg_clicked
            label = "✅" if done else str(num)
            if cols[c].button(label, key=f"fg_{idx}", disabled=done,
                              use_container_width=True):
                if num == st.session_state.fg_next:
                    st.session_state.fg_clicked.append(num)
                    st.session_state.fg_next += 1
                    if st.session_state.fg_next > total:
                        time_bonus = int(remaining * 5)
                        score = total * 10 + time_bonus
                        st.balloons()
                        st.success(f"🏆 Completed! Score: {score}")
                        log_performance("Focus Grid", score, diff)
                        st.session_state.fg_active = False
                    st.rerun()
                else:
                    st.warning("Wrong number! Stay in order.")
            idx += 1

    if st.button("🛑 Give up"):
        score = max(0, (st.session_state.fg_next - 1) * 10)
        log_performance("Focus Grid", score, diff)
        st.session_state.fg_active = False
        st.rerun()


# ============================================================================
# GAME 2 — KILLER INSTINCT BLASTER
# ============================================================================
def render_blaster():
    st.subheader("⚡ Killer Instinct Blaster — Reaction Timing")
    st.write(
        "Words flash on screen. Hit **STRIKE** the instant **QUEEN!!** appears — "
        "but never strike on a PAWN or ROOK. Faster reactions earn more points."
    )
    diff = st.selectbox("Difficulty", DIFFICULTIES, key="kb_diff")
    cfg = DIFF_CONFIG["Killer Instinct Blaster"][diff]
    st.info(f"Rounds: **{cfg['rounds']}**  •  Flash window: **{cfg['flash']}s**")

    if not st.session_state.kb_active:
        if st.button("▶️ Start Blaster", type="primary"):
            st.session_state.kb_active = True
            st.session_state.kb_round = 0
            st.session_state.kb_total = cfg["rounds"]
            st.session_state.kb_flash = cfg["flash"]
            st.session_state.kb_chance = cfg["queen_chance"]
            st.session_state.kb_reactions = []
            st.session_state.kb_awaiting = False
            st.rerun()
        return

    # Need a new flash?
    if not st.session_state.kb_awaiting:
        if st.session_state.kb_round >= st.session_state.kb_total:
            reacts = [r for r in st.session_state.kb_reactions if r > 0]
            hits = len(reacts)
            avg = sum(reacts) / hits if hits else 0
            base = hits * 50
            speed_bonus = int(max(0, (1.5 - avg) * 100)) if hits else 0
            score = base + speed_bonus
            st.success(
                f"🏁 Done! Correct strikes: {hits}/{st.session_state.kb_total}  "
                f"• Avg reaction: {avg:0.3f}s  • Score: {score}"
            )
            log_performance("Killer Instinct Blaster", score, diff)
            st.session_state.kb_active = False
            if st.button("Play again"):
                st.rerun()
            return

        is_queen = random.random() < st.session_state.kb_chance
        st.session_state.kb_is_queen = is_queen
        st.session_state.kb_current = "QUEEN!!" if is_queen else random.choice(
            ["PAWN", "ROOK", "BISHOP", "KNIGHT", "PAWN", "ROOK"]
        )
        st.session_state.kb_flash_time = time.time()
        st.session_state.kb_awaiting = True

    word = st.session_state.kb_current
    color = "#00e676" if st.session_state.kb_is_queen else "#ff5277"
    st.markdown(
        f"<div class='flash-box' style='color:{color};'>{word}</div>",
        unsafe_allow_html=True,
    )
    st.caption(f"Round {st.session_state.kb_round + 1} of {st.session_state.kb_total}")

    elapsed = time.time() - st.session_state.kb_flash_time

    c1, c2 = st.columns([2, 1])
    if c1.button("🗡️ STRIKE", type="primary", use_container_width=True):
        if st.session_state.kb_is_queen:
            if elapsed <= st.session_state.kb_flash:
                st.session_state.kb_reactions.append(elapsed)
                st.toast(f"Direct hit in {elapsed:0.3f}s!", icon="⚡")
            else:
                st.session_state.kb_reactions.append(0)
                st.toast("Too slow — the Queen escaped!", icon="🐢")
        else:
            st.session_state.kb_reactions.append(0)
            st.toast("Wrong target! Discipline matters.", icon="🚫")
        st.session_state.kb_round += 1
        st.session_state.kb_awaiting = False
        st.rerun()

    if c2.button("⏭️ Let it pass", use_container_width=True):
        if st.session_state.kb_is_queen:
            st.session_state.kb_reactions.append(0)
            st.toast("Missed the Queen!", icon="😬")
        else:
            st.toast("Good restraint!", icon="✅")
        st.session_state.kb_round += 1
        st.session_state.kb_awaiting = False
        st.rerun()


# ============================================================================
# GAME 3 — IMPULSE CONTROL GUARD
# ============================================================================
def render_impulse():
    st.subheader("🛡️ Impulse Control Guard — Patience & Emotion Control")
    st.write(
        "A power bar fills up. **Hold your fire** and only press **RELEASE** when the "
        "bar enters the green target zone. Spamming or early presses cost points."
    )
    diff = st.selectbox("Difficulty", DIFFICULTIES, key="ic_diff")
    cfg = DIFF_CONFIG["Impulse Control Guard"][diff]
    low = cfg["target"]
    high = min(100, low + cfg["window"])
    st.info(f"Target zone: **{low}% – {high}%**  •  Each click charges the bar.")

    if not st.session_state.ic_active:
        if st.button("▶️ Start Impulse Guard", type="primary"):
            st.session_state.ic_active = True
            st.session_state.ic_progress = 0.0
            st.session_state.ic_target = low
            st.session_state.ic_window = cfg["window"]
            st.session_state.ic_speed = cfg["speed"]
            st.session_state.ic_penalty = 0
            st.session_state.ic_result = None
            st.rerun()
        return

    prog = st.session_state.ic_progress
    low = st.session_state.ic_target
    high = min(100, low + st.session_state.ic_window)

    st.progress(min(1.0, prog / 100.0))
    st.markdown(f"### Charge: **{prog:0.0f}%**  (target {low}%–{high}%)")
    if st.session_state.ic_penalty:
        st.caption(f"Penalty points: -{st.session_state.ic_penalty}")

    c1, c2 = st.columns(2)
    if c1.button("⚡ CHARGE", use_container_width=True):
        st.session_state.ic_progress = min(100.0, prog + random.uniform(6, 12))
        # frantic spamming detection: charging past the zone penalizes
        if st.session_state.ic_progress > high:
            st.session_state.ic_penalty += 5
        st.rerun()

    if c2.button("🎯 RELEASE", type="primary", use_container_width=True):
        if prog < low:
            penalty = int((low - prog))
            score = max(0, 30 - penalty - st.session_state.ic_penalty)
            st.error(f"Too early! Released at {prog:0.0f}%. Score: {score}")
        elif prog > high:
            over = int(prog - high)
            score = max(0, 40 - over * 2 - st.session_state.ic_penalty)
            st.warning(f"Held too long / overcharged at {prog:0.0f}%. Score: {score}")
        else:
            score = max(0, 100 - st.session_state.ic_penalty)
            st.balloons()
            st.success(f"🎯 Perfect control at {prog:0.0f}%! Score: {score}")
        log_performance("Impulse Control Guard", score, diff)
        st.session_state.ic_active = False
        if st.button("Play again"):
            st.rerun()


# ============================================================================
# GAME 4 — MEMORY MATRIX
# ============================================================================
def render_memory():
    st.subheader("🧩 Memory Matrix — Spatial Concentration")
    st.write(
        "A sequence of tiles will light up. **Memorize the order**, then click the "
        "tiles in the exact same sequence."
    )
    diff = st.selectbox("Difficulty", DIFFICULTIES, key="mm_diff")
    cfg = DIFF_CONFIG["Memory Matrix"][diff]
    st.info(f"Grid: **{cfg['grid']}x{cfg['grid']}**  •  Sequence length: **{cfg['length']}**")

    if not st.session_state.mm_active:
        if st.button("▶️ Start Memory Matrix", type="primary"):
            grid = cfg["grid"]
            cells = list(range(grid * grid))
            seq = random.sample(cells, cfg["length"]) if cfg["length"] <= len(cells) \
                else [random.choice(cells) for _ in range(cfg["length"])]
            st.session_state.mm_active = True
            st.session_state.mm_grid = grid
            st.session_state.mm_seq = seq
            st.session_state.mm_input = []
            st.session_state.mm_show = True
            st.session_state.mm_show_start = time.time()
            st.rerun()
        return

    grid = st.session_state.mm_grid
    seq = st.session_state.mm_seq
    show_seconds = 1.0 + 0.6 * len(seq)

    # SHOW PHASE
    if st.session_state.mm_show:
        elapsed = time.time() - st.session_state.mm_show_start
        st.markdown("### 👀 Memorize this sequence!")
        order_map = {cell: i + 1 for i, cell in enumerate(seq)}
        idx = 0
        for r in range(grid):
            cols = st.columns(grid)
            for c in range(grid):
                if idx in order_map:
                    cols[c].button(f"🔵 {order_map[idx]}", key=f"mm_show_{idx}",
                                   disabled=True, use_container_width=True)
                else:
                    cols[c].button("⬜", key=f"mm_show_{idx}",
                                   disabled=True, use_container_width=True)
                idx += 1
        remaining = show_seconds - elapsed
        st.progress(min(1.0, elapsed / show_seconds))
        if remaining <= 0:
            st.session_state.mm_show = False
            st.rerun()
        else:
            st.caption(f"Hiding in {remaining:0.1f}s …")
            time.sleep(0.5)
            st.rerun()
        return

    # INPUT PHASE
    st.markdown(f"### 🧠 Repeat the sequence  ({len(st.session_state.mm_input)}/{len(seq)})")
    idx = 0
    for r in range(grid):
        cols = st.columns(grid)
        for c in range(grid):
            picked = idx in st.session_state.mm_input
            label = "🟢" if picked else "⬜"
            if cols[c].button(label, key=f"mm_in_{idx}", use_container_width=True):
                st.session_state.mm_input.append(idx)
                step = len(st.session_state.mm_input) - 1
                if seq[step] != idx:
                    correct = step
                    score = correct * 20
                    st.error(f"❌ Wrong tile! You recalled {correct} correctly. Score: {score}")
                    log_performance("Memory Matrix", score, diff)
                    st.session_state.mm_active = False
                elif len(st.session_state.mm_input) == len(seq):
                    score = len(seq) * 30
                    st.balloons()
                    st.success(f"🏆 Perfect recall! Score: {score}")
                    log_performance("Memory Matrix", score, diff)
                    st.session_state.mm_active = False
                st.rerun()
            idx += 1

    if not st.session_state.mm_active and st.button("Play again"):
        st.rerun()


# ============================================================================
# DASHBOARD
# ============================================================================
def render_dashboard():
    st.subheader("📊 Parent & Coach Performance Dashboard")

    if not st.session_state.history:
        st.info("No sessions recorded yet. Play a few games in the Training Arena to "
                "build a performance profile!")
        return

    df = pd.DataFrame(st.session_state.history)
    df = df.sort_values("timestamp").reset_index(drop=True)

    # METRIC CARDS
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Account Score", f"{st.session_state.account_score:,}")
    m2.metric("Sessions Played", len(df))
    m3.metric("Average Score", f"{df['score'].mean():0.0f}")
    m4.metric("Best Single Score", f"{df['score'].max():0.0f}")

    st.divider()

    # CONCENTRATION INDEX TREND
    st.markdown("#### 🎯 Concentration Index Trend Over Time")
    conc = df[df["category"].isin(["Concentration", "Memory"])]
    if not conc.empty:
        conc_series = conc.set_index("timestamp")["score"]
        st.line_chart(conc_series, height=260)
    else:
        st.caption("Play Focus Grid or Memory Matrix to populate this trend.")

    # REACTION SPEED PROGRESSION
    st.markdown("#### ⚡ Reaction Speed Progression")
    react = df[df["category"] == "Reaction"]
    if not react.empty:
        st.line_chart(react.set_index("timestamp")["score"], height=260)
    else:
        st.caption("Play Killer Instinct Blaster to populate this trend.")

    # IMPULSE CONTROL SUCCESS RATE
    st.markdown("#### 🛡️ Impulse Control Success Rate")
    imp = df[df["category"] == "Impulse"]
    if not imp.empty:
        imp = imp.copy()
        imp["success"] = (imp["score"] >= 60).astype(int) * 100
        st.bar_chart(imp.set_index("timestamp")["success"], height=260)
        rate = (imp["score"] >= 60).mean() * 100
        st.caption(f"Success rate (score ≥ 60): **{rate:0.0f}%**")
    else:
        st.caption("Play Impulse Control Guard to populate this trend.")

    st.divider()

    # SCORE BY GAME
    st.markdown("#### 🏅 Average Score by Game")
    by_game = df.groupby("game")["score"].mean()
    st.bar_chart(by_game, height=260)

    # HIGH SCORES
    st.markdown("#### 🥇 Personal Bests")
    hs = pd.DataFrame(
        [{"Game": g, "High Score": s} for g, s in st.session_state.high_scores.items()]
    )
    st.dataframe(hs, use_container_width=True, hide_index=True)

    st.divider()

    # TEXTUAL ASSESSMENT — SCORE VELOCITY
    st.markdown("#### 🧭 Coach's Assessment")
    assessment = build_assessment(df)
    st.markdown(assessment)

    # RAW LOG
    with st.expander("📜 View full performance log"):
        show = df.copy()
        show["timestamp"] = show["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        st.dataframe(show, use_container_width=True, hide_index=True)


def build_assessment(df):
    n = len(df)
    if n < 4:
        return (
            f"**{st.session_state.player_name}** has completed **{n}** session(s). "
            "Play at least 4 sessions to unlock a focus-velocity assessment. "
            "Early signs look encouraging — keep building the habit! 🌱"
        )

    half = n // 2
    first_avg = df.iloc[:half]["score"].mean()
    second_avg = df.iloc[half:]["score"].mean()
    velocity = second_avg - first_avg
    pct = (velocity / first_avg * 100) if first_avg else 0

    if velocity > 5:
        verdict = (
            f"📈 **Focus is clearly improving.** Recent scores average "
            f"**{second_avg:0.0f}** versus **{first_avg:0.0f}** earlier — a gain of "
            f"**{pct:+0.0f}%**. Concentration, reaction discipline, and self-control "
            "are trending in the right direction. Maintain the routine and gradually "
            "raise difficulty."
        )
    elif velocity < -5:
        verdict = (
            f"📉 **Focus has dipped recently.** Recent average **{second_avg:0.0f}** "
            f"vs **{first_avg:0.0f}** earlier ({pct:+0.0f}%). This is normal — fatigue "
            "or harder difficulty can cause this. Try shorter sessions at a comfortable "
            "level and celebrate small wins to rebuild momentum."
        )
    else:
        verdict = (
            f"➡️ **Performance is steady.** Recent average **{second_avg:0.0f}** vs "
            f"**{first_avg:0.0f}** earlier ({pct:+0.0f}%). Consistency is a strength. "
            "Introduce a higher difficulty in one game to spark new growth."
        )

    strongest = df.groupby("game")["score"].mean().idxmax()
    weakest = df.groupby("game")["score"].mean().idxmin()
    verdict += (
        f"\n\n**Strongest area:** {strongest}.  \n"
        f"**Area to develop:** {weakest} — schedule a little extra practice here."
    )
    return verdict


# ============================================================================
# ABOUT
# ============================================================================
def render_about():
    st.subheader("ℹ️ About Mend")
    st.markdown(
        """
**Mend** is a cognitive training platform designed for young chess players who
struggle with concentration lapses, ADHD, hyperactivity, slow reaction times,
and emotional control under pressure.

Each game targets a specific cognitive skill that translates directly to the board:

| Game | Skill | Helps With |
|------|-------|-----------|
| 🎯 Focus Grid | Sustained attention | ADHD, concentration lapses |
| ⚡ Killer Instinct Blaster | Reaction timing | Slow reactions, alertness |
| 🛡️ Impulse Control Guard | Patience & restraint | Hyperactivity, blunders, emotion |
| 🧩 Memory Matrix | Spatial memory | Board visualization, recall |

Three difficulty levels — **Beginner, Intermediate, Master** — create 12 distinct
training variations. The **Parent & Coach Dashboard** turns every session into
trackable progress so improvement is visible and motivating.

*Built as a training aid — not a medical or diagnostic tool.*
        """
    )


# ----------------------------------------------------------------------------
# ROUTER
# ----------------------------------------------------------------------------
if page == "🎯 Training Arena":
    game = st.selectbox(
        "Choose your training game",
        list(DIFF_CONFIG.keys()),
        format_func=lambda g: {
            "Focus Grid": "🎯 Focus Grid",
            "Killer Instinct Blaster": "⚡ Killer Instinct Blaster",
            "Impulse Control Guard": "🛡️ Impulse Control Guard",
            "Memory Matrix": "🧩 Memory Matrix",
        }[g],
    )
    st.divider()
    if game == "Focus Grid":
        render_focus_grid()
    elif game == "Killer Instinct Blaster":
        render_blaster()
    elif game == "Impulse Control Guard":
        render_impulse()
    elif game == "Memory Matrix":
        render_memory()

elif page == "📊 Parent & Coach Dashboard":
    render_dashboard()

else:
    render_about()
