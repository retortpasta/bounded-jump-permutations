"""Certify the dominant pole and asymptotic constant using exact arithmetic."""

import json
from fractions import Fraction
from pathlib import Path


def graeffe(coefficients):
    """Coefficients of E(x)^2 - x O(x)^2 for f(x) = E(x^2) + x O(x^2)."""
    result = [0] * len(coefficients)
    for i, a in enumerate(coefficients):
        sign = -1 if i % 2 else 1
        result[i] += sign * a * a
        for j in range(i % 2, i, 2):
            result[(i + j) // 2] += 2 * sign * a * coefficients[j]
    return result


def horner_range(coefficients, lo, hi, scale):
    """Enclose f([lo, hi]/scale) by integer lower and upper bounds divided by scale."""
    left = right = 0
    for coefficient in reversed(coefficients):
        products = (left * lo, left * hi, right * lo, right * hi)
        left = coefficient * scale + min(products) // scale
        right = coefficient * scale - ((-max(products)) // scale)
    return left, right


def format_bounds(lo, hi, digits):
    size = 10**digits
    floor = (lo.numerator * size) // lo.denominator
    ceiling = -((-hi.numerator * size) // hi.denominator)

    def decimal(value):
        whole, part = divmod(value, size)
        return f"{whole}.{part:0{digits}d}"

    return f"[{decimal(floor)}, {decimal(ceiling)}]"


def main():
    source = Path(__file__).resolve().parent / "data" / "width-5.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    numerator = data["numerator"]
    denominator = data["denominator"]
    transformed = denominator
    for _ in range(5):
        transformed = graeffe(transformed)

    # Scale every |h_i| r^i by the same integer, for r = (7/24)^32.
    # Strict dominance of the linear term gives one enclosed zero by Rouché.
    degree = len(transformed) - 1
    terms = [abs(h) * 7**(32*i) * 24**(32*(degree-i))
             for i, h in enumerate(transformed)]
    share = Fraction(terms[1], sum(terms))
    if share <= Fraction(1, 2):
        raise ArithmeticError("The linear term does not dominate on the circle.")

    # Endpoints and interval-polynomial bounds use fixed-point integers. Each
    # lower product rounds down and each upper product rounds up in horner_range.
    scale = 10**60
    lo, hi = 28561 * scale // 100000, 28562 * scale // 100000
    if horner_range(denominator, lo, lo, scale)[0] <= 0:
        raise ArithmeticError("Lower endpoint does not certify Q > 0.")
    if horner_range(denominator, hi, hi, scale)[1] >= 0:
        raise ArithmeticError("Upper endpoint does not certify Q < 0.")
    while hi - lo > scale // 10**40:
        mid = (lo + hi) // 2
        left, right = horner_range(denominator, mid, mid, scale)
        if left > 0:
            lo = mid
        elif right < 0:
            hi = mid
        else:
            raise ArithmeticError("Increase internal precision to determine the sign.")

    derivative = [i * coefficient for i, coefficient in enumerate(denominator) if i]
    p_min, p_max = horner_range(numerator, lo, hi, scale)
    q_min, q_max = horner_range(derivative, lo, hi, scale)
    if p_min <= 0 or q_max >= 0:
        raise ArithmeticError("Failed to certify a positive simple-pole prefactor.")
    # The coefficient of 1/(1-z/rho) is P(rho)/(rho * (-Q'(rho))).
    prefactor_min = Fraction(p_min * scale, hi * (-q_min))
    prefactor_max = Fraction(p_max * scale, lo * (-q_max))
    print("Linear term's share on the Graeffe circle:", format_bounds(share, share, 12))
    print("Dominant pole rho:", format_bounds(Fraction(lo, scale), Fraction(hi, scale), 22))
    print("Growth rate 1/rho:", format_bounds(Fraction(scale, hi), Fraction(scale, lo), 22))
    print("Asymptotic prefactor:", format_bounds(prefactor_min, prefactor_max, 22))


if __name__ == "__main__":
    main()
