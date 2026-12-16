"""Algorithm Playground: an interactive sorting and searching visualizer (Streamlit)."""
import random
import time

import pandas as pd
import streamlit as st

import algorithms as alg

st.set_page_config(page_title="Algorithm Playground", page_icon="📊", layout="wide")

COLORS = {"base": "#4C78A8", "compare": "#F2C14E", "swap": "#E4572E", "done": "#59A96A",
          "off": "#D9D9D9", "probe": "#F2C14E", "found": "#59A96A"}


# ------------------------------ rendering ------------------------------
def bars_svg(arr, compared, swapped, done, width=640, height=260):
    n, top = len(arr), max(arr)
    w = width / n
    parts = [f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
             f'style="width:100%;background:#fafafa;border-radius:8px">']
    for i, v in enumerate(arr):
        color = (COLORS["swap"] if i in swapped else COLORS["compare"] if i in compared
                 else COLORS["done"] if i in done else COLORS["base"])
        h = max(2, v / top * (height - 10))
        parts.append(f'<rect x="{i * w + 0.5:.1f}" y="{height - h:.1f}" width="{max(w - 1, 1):.1f}" '
                     f'height="{h:.1f}" fill="{color}"/>')
    parts.append("</svg>")
    return "".join(parts)


def cells_svg(arr, lo, hi, probe, found):
    n = len(arr)
    cols = min(n, 25)
    size, rows = 28, -(-n // cols)
    parts = [f'<svg viewBox="0 0 {cols * size} {rows * size}" xmlns="http://www.w3.org/2000/svg" '
             f'style="width:100%;max-width:760px">']
    for i, v in enumerate(arr):
        x, y = (i % cols) * size, (i // cols) * size
        color = (COLORS["found"] if i == found else COLORS["probe"] if i == probe
                 else COLORS["base"] if lo <= i <= hi else COLORS["off"])
        txt = "#fff" if color in (COLORS["base"], COLORS["found"]) else "#333"
        parts.append(f'<rect x="{x + 1}" y="{y + 1}" width="{size - 2}" height="{size - 2}" rx="4" fill="{color}"/>'
                     f'<text x="{x + size / 2}" y="{y + size / 2 + 4}" font-size="10" text-anchor="middle" '
                     f'fill="{txt}">{v}</text>')
    parts.append("</svg>")
    return "".join(parts)


def stats_text(stats, step, finished):
    state = "✅ Sorted!" if finished else "Sorting..."
    return (f"**{state}** &nbsp; Comparisons: **{stats['comparisons']}** &nbsp; "
            f"Moves/writes: **{stats['moves']}** &nbsp; Steps: **{step}**")


def legend():
    st.markdown(
        '<span style="color:#F2C14E">■</span> comparing &nbsp; '
        '<span style="color:#E4572E">■</span> swapping/writing &nbsp; '
        '<span style="color:#59A96A">■</span> in final position &nbsp; '
        '<span style="color:#4C78A8">■</span> unsorted', unsafe_allow_html=True)


def new_data(kind, size):
    return alg.make_data(kind, size)


# ------------------------------ sidebar ------------------------------
st.title("📊 Algorithm Playground")
st.caption("Watch sorting and searching algorithms think, one step at a time.")

tab_sort, tab_race, tab_search = st.tabs(["🔀 Sort Visualizer", "🏁 Race Mode", "🔍 Search & Guess"])

# ------------------------------ TAB 1: single sort ------------------------------
with tab_sort:
    c1, c2, c3, c4 = st.columns(4)
    algo = c1.selectbox("Algorithm", list(alg.SORTS), key="algo1")
    kind = c2.selectbox("Data shape", ["Random", "Nearly sorted", "Reversed", "Few unique values"], key="kind1")
    size = c3.slider("Array size", 5, 80, 30, key="size1")
    delay = c4.slider("Delay per step (s)", 0.0, 0.3, 0.03, 0.01, key="delay1")
    st.info(f"**{algo}**: {alg.COMPLEXITY[algo]}")

    if "data1" not in st.session_state or st.session_state.get("sig1") != (kind, size):
        st.session_state.data1 = new_data(kind, size)
        st.session_state.sig1 = (kind, size)
    b1, b2 = st.columns([1, 1])
    start = b1.button("▶ Start", type="primary", key="start1")
    if b2.button("🎲 New data", key="new1"):
        st.session_state.data1 = new_data(kind, size)

    legend()
    view, info = st.empty(), st.empty()
    data = st.session_state.data1
    view.markdown(bars_svg(data, (), (), ()), unsafe_allow_html=True)

    if start:
        stats = alg.new_stats()
        gen = alg.SORTS[algo](data, stats)
        step = 0
        for arr, cmp_, swp, done in gen:
            step += 1
            view.markdown(bars_svg(arr, cmp_, swp, done), unsafe_allow_html=True)
            info.markdown(stats_text(stats, step, len(done) == len(arr)), unsafe_allow_html=True)
            if delay:
                time.sleep(delay)
        st.balloons()

# ------------------------------ TAB 2: race ------------------------------
with tab_race:
    r1, r2, r3, r4 = st.columns(4)
    left_algo = r1.selectbox("Left", list(alg.SORTS), index=0, key="left")
    right_algo = r2.selectbox("Right", list(alg.SORTS), index=3, key="right")
    rkind = r3.selectbox("Data shape", ["Random", "Nearly sorted", "Reversed", "Few unique values"], key="kind2")
    rsize = r4.slider("Array size", 5, 80, 40, key="size2")
    rdelay = st.slider("Delay per step (s)", 0.0, 0.2, 0.01, 0.01, key="delay2")

    if st.button("🏁 Race!", type="primary"):
        data = new_data(rkind, rsize)
        cols = st.columns(2)
        names, gens, stats_l, views, infos = [left_algo, right_algo], [], [], [], []
        for col, name in zip(cols, names):
            col.subheader(name)
            views.append(col.empty())
            infos.append(col.empty())
            s = alg.new_stats()
            stats_l.append(s)
            gens.append(alg.SORTS[name](data, s))
        steps, finished, place = [0, 0], [False, False], []
        while not all(finished):
            for k in range(2):
                if finished[k]:
                    continue
                try:
                    arr, cmp_, swp, done = next(gens[k])
                except StopIteration:
                    finished[k] = True
                    continue
                steps[k] += 1
                views[k].markdown(bars_svg(arr, cmp_, swp, done), unsafe_allow_html=True)
                is_done = len(done) == len(arr)
                infos[k].markdown(stats_text(stats_l[k], steps[k], is_done), unsafe_allow_html=True)
                if is_done and k not in place:
                    place.append(k)
            if rdelay:
                time.sleep(rdelay)
        if place:
            winner = names[place[0]]
            if names[0] == names[1]:
                st.success("Same algorithm on both sides, so it's a tie!")
            else:
                st.success(f"🏆 {winner} finished first (fewer steps).")

# ------------------------------ TAB 3: search ------------------------------
with tab_search:
    st.subheader("Linear vs. Binary Search")
    s1, s2, s3 = st.columns(3)
    n = s1.slider("List size", 5, 100, 40, key="n_search")
    arr = list(range(2, 2 * n + 1, 2))  # sorted even numbers
    target = s2.number_input("Target (even numbers 2.." + str(2 * n) + "; odd = not in list)",
                             min_value=1, max_value=2 * n + 1, value=2 * (n // 3), key="target")
    sdelay = s3.slider("Delay (s)", 0.0, 1.0, 0.3, 0.05, key="sdelay")

    if st.button("🔍 Run both searches", type="primary"):
        for name, fn in (("Linear Search", alg.linear_search), ("Binary Search", alg.binary_search)):
            st.markdown(f"**{name}**")
            view, info = st.empty(), st.empty()
            probes, found = 0, None
            for lo, hi, probe, found in fn(arr, target):
                if probe is not None:
                    probes += 1
                view.markdown(cells_svg(arr, lo, hi, probe, found), unsafe_allow_html=True)
                info.markdown(f"Checks so far: **{probes}**")
                time.sleep(sdelay)
            info.markdown(f"Checks: **{probes}** — " + ("✅ found it" if found is not None else "❌ not in list"))

    st.divider()
    st.subheader("Why O(log n) matters: scaling")
    sizes = [10, 100, 1_000, 10_000, 100_000, 1_000_000]
    rows = [{"List size": f"{m:,}", "Linear (worst case)": m,
             "Binary (worst case)": alg.worst_case_binary(m)} for m in sizes]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.caption("Binary search needs a **sorted** list, which is why sorting matters. "
               "Doubling the list adds only one extra step.")

    st.divider()
    st.subheader("🎮 Guessing game: can you beat binary search?")
    st.write("I'm thinking of a number from 1 to 100. Guess it using my higher/lower hints!")
    ss = st.session_state
    if "secret" not in ss:
        ss.secret, ss.guesses, ss.hint = random.randint(1, 100), [], "Make your first guess."
    guess = st.number_input("Your guess", 1, 100, 50, key="guess_in")
    g1, g2 = st.columns(2)
    if g1.button("Guess"):
        ss.guesses.append(guess)
        if guess == ss.secret:
            ss.hint = (f"🎉 Correct in {len(ss.guesses)} guesses! Binary search needs at most "
                       f"{alg.worst_case_binary(100)} for 1–100.")
        else:
            ss.hint = "⬆️ Higher!" if guess < ss.secret else "⬇️ Lower!"
    if g2.button("New game"):
        ss.secret, ss.guesses, ss.hint = random.randint(1, 100), [], "New number chosen. Guess!"
    st.markdown(f"**{ss.hint}**  \nGuesses so far: {ss.guesses}")
