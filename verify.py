"""Verify the three published coefficient files over the integers and a prime field."""

import argparse
import hashlib
import json
from pathlib import Path

from transfer import build_transfer, permutation_counts


DATA = Path(__file__).resolve().parent / "data"
# Independent expansions of the rational functions posted 8 April 2016:
# A174700 (Andrew Howroyd) and A174701 (Alois P. Heinz). Each digest is of
# [numerator,denominator], ascending powers, Q(0)=1, compact JSON, ASCII.
OEIS_DIGESTS = {
    3: "543a127c9c450299836bea4735912ac03a36d1e9a75c62853b8218cf0aa0683b",
    4: "da72e28ae83ec6a56090dc1cf0712cdf660c037a3c9420be3233f8902145a6e2",
}
# Reachable states, nonzero matrix entries, denominator degree, numerator degree.
EXPECTED = {3: (36, 100, 19, 20), 4: (168, 656, 67, 68), 5: (921, 4743, 238, 239)}
PRIME = 1_000_003


def require(condition, message):
    if not condition:
        raise ValueError(message)


def subset_count(width, n):
    """Independent Held–Karp count by visited subset and last symbol."""
    if n == 0:
        return 1
    reachable = [0] * n
    for i in range(n):
        for j in range(n):
            if 0 < abs(i - j) <= width:
                reachable[i] |= 1 << j
    counts = [[0] * n for _ in range(1 << n)]
    for i in range(n):
        counts[1 << i][i] = 1
    for mask, endings in enumerate(counts):
        for last, count in enumerate(endings):
            if count:
                choices = reachable[last] & ~mask
                while choices:
                    bit = choices & -choices
                    choices -= bit
                    counts[mask | bit][bit.bit_length() - 1] += count
    return sum(counts[-1])


def trim(coefficients):
    while coefficients and coefficients[-1] == 0:
        coefficients.pop()
    return coefficients


def coprime_mod_prime(numerator, denominator):
    """Euclidean algorithm for ascending coefficient arrays over F_p."""
    a = [value % PRIME for value in numerator]
    b = [value % PRIME for value in denominator]
    require(a[-1] and b[-1], "reduction would lower a polynomial degree")
    while b:
        inverse_lead = pow(b[-1], -1, PRIME)
        while len(a) >= len(b):
            offset = len(a) - len(b)
            scale = a[-1] * inverse_lead % PRIME
            for j, value in enumerate(b):
                a[offset + j] = (a[offset + j] - scale * value) % PRIME
            trim(a)
        a, b = b, a
    return len(a) == 1


def verify(width):
    pair = json.loads((DATA / f"width-{width}.json").read_text())
    num, den = pair["numerator"], pair["denominator"]
    expected_states, expected_entries, d, m = EXPECTED[width]
    require(len(num) == m + 1 and len(den) == d + 1, "unexpected degree")
    require(num[0] == den[0] == 1, "wrong constant term")
    require(coprime_mod_prime(num, den), "nonconstant common divisor")
    if width in OEIS_DIGESTS:
        canonical = json.dumps([num, den], separators=(",", ":")).encode("ascii")
        require(hashlib.sha256(canonical).hexdigest() == OEIS_DIGESTS[width],
                "fraction differs from the OEIS expression")

    graph = build_transfer(width)
    states = len(graph.rows)
    require(states == expected_states, "unexpected number of states")
    require(sum(map(len, graph.rows)) == expected_entries, "unexpected edge count")

    # At n >= d+2, every a_{n-i} in the residual is twice a matrix coefficient.
    # At n > m, the numerator contributes zero. Cayley–Hamilton therefore
    # propagates a block of 'states' consecutive zero residuals from this index.
    first = max(m + 1, d + 2)
    last = first + states - 1
    terms = permutation_counts(graph, max(last, 101))
    for n in range(13):
        require(terms[n] == subset_count(width, n),
                f"subset enumeration disagrees at n={n}")
    for n in range(last + 1):
        actual = sum(den[i] * terms[n - i] for i in range(min(n, d) + 1))
        expected = num[n] if n <= m else 0
        require(actual == expected, f"residual mismatch at n={n}")
    print(f"k={width}: {states} states, reduced denominator degree {d}, "
          f"zero residuals n={first}..{last}; a(101)={terms[101]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, choices=(3, 4, 5), nargs="?",
                        help="default: verify all three widths")
    args = parser.parse_args()
    for width in ((args.width,) if args.width else (3, 4, 5)):
        verify(width)
