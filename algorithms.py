"""Sorting and searching algorithms written as generators.

Every sorting generator yields a "frame" after each meaningful step, so the
GUI can animate it. A frame is a tuple: (array_copy, compared, swapped, done)
  compared: indices being compared
  swapped:  indices just moved/written
  done:     indices known to be in their final position
`stats` is a dict the algorithm updates: {"comparisons": int, "moves": int}
"""
import math
import random


def make_data(kind, n):
    """Generate test data of different shapes."""
    if kind == "Random":
        data = list(range(1, n + 1))
        random.shuffle(data)
    elif kind == "Nearly sorted":
        data = list(range(1, n + 1))
        for _ in range(max(1, n // 10)):
            i, j = random.randrange(n), random.randrange(n)
            data[i], data[j] = data[j], data[i]
    elif kind == "Reversed":
        data = list(range(n, 0, -1))
    else:  # "Few unique values"
        data = [random.choice([n // 4, n // 2, 3 * n // 4, n]) or 1 for _ in range(n)]
    return data


def _frame(a, compared=(), swapped=(), done=()):
    return (a[:], tuple(compared), tuple(swapped), set(done))


def new_stats():
    return {"comparisons": 0, "moves": 0}


# ------------------------------ SORTING ------------------------------
def bubble_sort(arr, s):
    a, n = arr[:], len(arr)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):
            s["comparisons"] += 1
            yield _frame(a, compared=(j, j + 1), done=range(n - i, n))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                s["moves"] += 1
                swapped = True
                yield _frame(a, swapped=(j, j + 1), done=range(n - i, n))
        if not swapped:
            break
    yield _frame(a, done=range(n))


def insertion_sort(arr, s):
    a, n = arr[:], len(arr)
    for i in range(1, n):
        j = i
        while j > 0:
            s["comparisons"] += 1
            yield _frame(a, compared=(j - 1, j))
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                s["moves"] += 1
                yield _frame(a, swapped=(j - 1, j))
                j -= 1
            else:
                break
    yield _frame(a, done=range(n))


def selection_sort(arr, s):
    a, n = arr[:], len(arr)
    for i in range(n):
        m = i
        for j in range(i + 1, n):
            s["comparisons"] += 1
            yield _frame(a, compared=(m, j), done=range(i))
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            s["moves"] += 1
            yield _frame(a, swapped=(i, m), done=range(i))
    yield _frame(a, done=range(n))


def merge_sort(arr, s):
    a, n = arr[:], len(arr)

    def rec(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        yield from rec(lo, mid)
        yield from rec(mid, hi)
        left, right = a[lo:mid], a[mid:hi]
        i = j = 0
        k = lo
        while i < len(left) and j < len(right):
            s["comparisons"] += 1
            yield _frame(a, compared=(lo + i, mid + j))
            if left[i] <= right[j]:
                a[k] = left[i]
                i += 1
            else:
                a[k] = right[j]
                j += 1
            s["moves"] += 1
            yield _frame(a, swapped=(k,))
            k += 1
        for rest in (left[i:], right[j:]):
            for v in rest:
                a[k] = v
                s["moves"] += 1
                yield _frame(a, swapped=(k,))
                k += 1

    yield from rec(0, n)
    yield _frame(a, done=range(n))


def quick_sort(arr, s):
    a, n = arr[:], len(arr)
    done = set()

    def rec(lo, hi):
        if lo > hi:
            return
        if lo == hi:
            done.add(lo)
            return
        pivot = a[hi]
        p = lo
        for j in range(lo, hi):
            s["comparisons"] += 1
            yield _frame(a, compared=(j, hi), done=done)
            if a[j] < pivot:
                if p != j:
                    a[p], a[j] = a[j], a[p]
                    s["moves"] += 1
                    yield _frame(a, swapped=(p, j), done=done)
                p += 1
        if p != hi:
            a[p], a[hi] = a[hi], a[p]
            s["moves"] += 1
            yield _frame(a, swapped=(p, hi), done=done)
        done.add(p)
        yield from rec(lo, p - 1)
        yield from rec(p + 1, hi)

    yield from rec(0, n - 1)
    yield _frame(a, done=range(n))


SORTS = {
    "Bubble Sort": bubble_sort,
    "Insertion Sort": insertion_sort,
    "Selection Sort": selection_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}

COMPLEXITY = {
    "Bubble Sort": "O(n²) average and worst, O(n) best (already sorted)",
    "Insertion Sort": "O(n²) average and worst, O(n) best (already sorted)",
    "Selection Sort": "O(n²) in every case",
    "Merge Sort": "O(n log n) in every case",
    "Quick Sort": "O(n log n) average, O(n²) worst",
}


# ------------------------------ SEARCHING ------------------------------
# Search frames: (lo, hi, probe, found_index_or_None). Cells outside lo..hi are eliminated.
def linear_search(arr, target):
    n = len(arr)
    for i in range(n):
        yield (i, n - 1, i, None)
        if arr[i] == target:
            yield (i, n - 1, i, i)
            return
    yield (n, n - 1, None, None)


def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        yield (lo, hi, mid, None)
        if arr[mid] == target:
            yield (lo, hi, mid, mid)
            return
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    yield (lo, hi, None, None)


def count_steps(search_fn, n, target):
    """Count probes without animating (works on range(n), so no memory needed)."""
    steps = 0
    for frame in search_fn(range(n), target):
        if frame[2] is not None and frame[3] is None:
            steps += 1
    return steps + 1 if steps or n else 0


def worst_case_binary(n):
    return math.floor(math.log2(n)) + 1 if n > 0 else 0
