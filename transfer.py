"""Count permutations with bounded jumps by growing a spanning linear forest."""

from collections import Counter
from itertools import combinations
from typing import NamedTuple


class Frontier(NamedTuple):
    """Degrees and component labels, from oldest to newest active vertex."""

    degrees: tuple
    labels: tuple


def successors(frontier, width):
    """Yield one target per accepted choice of incident edges at the next vertex."""
    degrees, labels = frontier
    available = [i for i, degree in enumerate(degrees) if degree < 2]
    new_label = len(labels)  # Canonical existing labels are strictly smaller.

    for size in range(3):
        for chosen in combinations(available, size):
            joined = {labels[i] for i in chosen}
            if len(joined) != size:
                continue  # Two edges into the same path would make a cycle.

            new_degrees = [degree + (i in chosen) for i, degree in enumerate(degrees)]
            new_degrees.append(size)
            new_labels = [new_label if label in joined else label for label in labels]
            new_labels.append(new_label)

            if len(new_labels) > width:
                if new_labels[0] not in new_labels[1:]:
                    continue  # A component has lost its last vertex in the window.
                new_labels = new_labels[1:]
                new_degrees = new_degrees[1:]

            # Give components consecutive names in the order they first appear.
            renumber = {}
            labels_canonical = tuple(renumber.setdefault(label, len(renumber))
                                     for label in new_labels)
            components = len(renumber)

            # Every path component, even an isolated vertex, has two free ends.
            free_here = sum(2 - degree for degree in new_degrees)
            if 2 * components - free_here > 2:
                continue  # A completed spanning path has only two free ends.
            if components > 1:
                extendible = {label for degree, label in zip(new_degrees, labels_canonical)
                              if degree < 2}
                if len(extendible) < components:
                    continue  # A sealed path cannot join the other components.

            yield Frontier(tuple(new_degrees), labels_canonical)


class Transfer(NamedTuple):
    """Sparse integer matrix (rows of (target, multiplicity)) and terminal states."""

    rows: list
    terminal: list


def build_transfer(width):
    """Explore reachable frontiers, including the empty state at index zero."""
    if width < 1:
        raise ValueError("width must be positive")
    empty = Frontier((), ())
    states = [empty]
    indices = {empty: 0}
    rows = []
    terminal = []
    # Appended states are visited in a later iteration.
    for state in states:
        row = []
        for target, multiplicity in Counter(successors(state, width)).items():
            if target not in indices:
                indices[target] = len(states)
                states.append(target)
            row.append((indices[target], multiplicity))
        rows.append(row)
        terminal.append(len(set(state.labels)) == 1)
    return Transfer(rows, terminal)


def permutation_counts(transfer, last_n):
    """Return integer counts for n=0,...,last_n, with the empty permutation included."""
    if last_n < 0:
        raise ValueError("last_n must be nonnegative")
    rows, terminal = transfer
    vector = [0] * len(rows)
    vector[0] = 1
    counts = [1]
    for n in range(1, last_n + 1):
        next_vector = [0] * len(rows)
        for count, row in zip(vector, rows):
            if count:
                for target, multiplicity in row:
                    next_vector[target] += count * multiplicity
        vector = next_vector
        paths = sum(count for count, accepted in zip(vector, terminal) if accepted)
        counts.append(paths if n == 1 else 2 * paths)
    return counts
