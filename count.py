"""Compute a coefficient of a certified rational generating function."""
import argparse
import json
import sys
from pathlib import Path


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def coefficient(numerator, denominator, n, modulus=None):
    """Select degree n by taking the even or odd part at each step."""
    while n:
        reflected = [(-a if i % 2 else a) for i, a in enumerate(denominator)]
        # Multiplying top and bottom by Q(-x) makes the denominator even.
        numerator = multiply(numerator, reflected)[n % 2::2]
        denominator = multiply(denominator, reflected)[::2]
        if modulus is not None:
            numerator = [a % modulus for a in numerator]
            denominator = [a % modulus for a in denominator]
        n //= 2
    # Before modular reduction, the constant term of the denominator is 1.
    return numerator[0] if modulus is None else numerator[0] % modulus


def main():
    parser = argparse.ArgumentParser(description="Count directed permutations with bounded jumps.")
    parser.add_argument("width", type=int, choices=[3, 4, 5], help="maximum adjacent difference")
    parser.add_argument("n", type=int, help="number of labels")
    parser.add_argument("--mod", type=int, help="return the residue modulo this positive integer")
    args = parser.parse_args()
    if args.n < 0 or (args.mod is not None and args.mod < 1):
        parser.error("n must be nonnegative and the modulus must be positive")
    path = Path(__file__).resolve().parent / "data" / f"width-{args.width}.json"
    fraction = json.loads(path.read_text())
    value = coefficient(fraction["numerator"], fraction["denominator"], args.n, args.mod)
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    print(value)


if __name__ == "__main__":
    main()
