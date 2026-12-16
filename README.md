# 📊 Algorithm Playground

🎥 **Demo video:** [Watch the demo](https://drive.google.com/file/d/1MSLqFinrY53Wr5efPXKi3BRTU6EcUd1V/view?usp=sharing)

An interactive Streamlit app that visualizes how sorting and searching algorithms work, step by step.

## Features

- **Sort Visualizer:** Bubble, Insertion, Selection, Merge and Quick Sort, animated as colored bars (yellow = comparing, red = swapping/writing, green = final position). Live counters for comparisons, moves and steps.
- **Data shapes:** random, nearly sorted, reversed, and few unique values, to see how each algorithm's performance changes.
- **Race Mode:** run two algorithms side by side on identical data.
- **Search & Guess:** animated linear vs. binary search, a scaling table (10 to 1,000,000 items), and a higher/lower guessing game that compares you to binary search.

## How it works

Each algorithm is a Python **generator** (`algorithms.py`) that `yield`s a snapshot after every step. The GUI (`app.py`) simply loops over the generator and redraws, so the algorithms stay clean and the visualization is decoupled from the logic.

## Installation

Requires Python 3.9+.

```bash
git clone https://github.com/YOUR-USERNAME/algorithm-playground.git
cd algorithm-playground
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

## Project structure

```
app.py            # Streamlit GUI
algorithms.py     # Sorting/searching generators + data generation
requirements.txt  # Python packages to install
assets/           # screenshots
```

## Lessons Learned

- **Generators are great for animations.** I wrote each algorithm as a Python generator that `yield`s after every step. This let me keep the algorithm code simple and let the app draw each step separately.
- **Seeing an algorithm is better than reading about it.** Watching bubble sort and merge sort race made the difference between slow and fast algorithms much easier to understand than the Big-O notation alone.
- **Streamlit reruns the whole script** every time you click something. I learned to use `st.session_state` to remember things (like the array and the guessing game number) and `st.empty()` to update the screen during an animation.
- **Testing matters.** I checked that all five sorting algorithms and both search algorithms gave correct answers on different kinds of data before building the screens.
- **Setting up is part of programming.** Getting Python, `pip`, and Streamlit working on my computer took some trial and error, and I learned to use `python3 -m pip` and virtual environments.

## Opportunities

- Add heap sort, shell sort and a pause/step-forward button
- Sound for comparisons, and a custom-array input box
- Deploy on Streamlit Community Cloud

## Wins

- I built a working app with three tabs: a sort visualizer, a race mode, and a search tab with a guessing game.
- I'm most proud of **Race Mode**, because it lets you see two algorithms run on the same data at the same time and shows which one is faster.
- The app shows live counts of comparisons and moves, so you can see *why* some algorithms are faster, not just which one wins.
- The algorithms are kept in their own file (`algorithms.py`), separate from the screen code (`app.py`), which keeps the project organized and easy to read.
- I got the whole project running on my own computer and ready to share on GitHub.
