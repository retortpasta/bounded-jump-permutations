"""Compare the certified fractions with published formulas and OEIS data files."""

import hashlib
import json
from itertools import zip_longest
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def check_published_fraction(source, certified):
    """Expand polynomial part + numerator / (product of denominator factors)."""
    denominator = [1]
    for factor, power in source["denominator_factors"]:
        for _ in range(power):
            denominator = multiply(denominator, factor)
    correction = multiply(denominator, source["polynomial_part"])
    numerator = [a + b for a, b in zip_longest(
        correction, source["fraction_numerator"], fillvalue=0)]
    assert denominator == certified["denominator"]
    assert numerator == certified["numerator"]


def coefficients(fraction, last_n):
    """Power-series division with the constant denominator coefficient equal to 1."""
    p, q = fraction["numerator"], fraction["denominator"]
    assert q[0] == 1
    sequence = []
    for n in range(last_n + 1):
        convolution = sum(q[i] * sequence[n - i]
                          for i in range(1, min(n + 1, len(q))))
        sequence.append((p[n] if n < len(p) else 0) - convolution)
    return sequence


def main():
    references = json.loads((DATA / "literature.json").read_text())
    for width in (3, 4, 5):
        source = references[str(width)]
        certified = json.loads((DATA / f"width-{width}.json").read_text())
        if "fraction_numerator" in source:
            check_published_fraction(source, certified)
            print(f"{source['entry']}: exact published fraction matches.")

        record = source["bfile"]
        first, last = record["first_n"], record["last_n"]
        seq = coefficients(certified, last + 1)
        encoded = "".join(f"{n} {seq[n]}\n" for n in range(first, last + 1)).encode("ascii")
        assert len(encoded) == record["size"]
        assert hashlib.sha256(encoded).hexdigest() == record["sha256"]
        print(f"{source['entry']}: {first} <= n <= {last} matches the published "
              "b-file byte for byte (SHA-256).")
        if width == 5:
            print(f"a({last})   = {seq[last]}")
            print(f"a({last + 1})   = {seq[last + 1]}")


if __name__ == "__main__":
    main()
