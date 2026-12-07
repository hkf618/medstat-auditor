"""Check transcribed manuscript summary statistics. Requires Python 3.8+."""

import argparse
import json
import math
import re
from fractions import Fraction


def reported_number(text):
    """Keep the decimal precision the authors printed, including trailing zeros."""
    token = text.strip().replace("−", "-")
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", token):
        raise ValueError("Use a printed decimal numeral, such as 2.00 or .05.")
    digits = len(token.partition(".")[2])
    return Fraction(token), Fraction(1, 2 * 10**digits)


def check_percent(percent, total, count=None):
    value, half_unit = reported_number(percent)
    if total <= 0 or not 0 <= value <= 100:
        raise ValueError("The denominator must be positive and the percentage within 0 to 100.")
    if count is not None and not 0 <= count <= total:
        raise ValueError("The count must be within 0 and the denominator.")
    lower = (value - half_unit) * total / 100
    upper = (value + half_unit) * total / 100
    first, last = max(0, math.ceil(lower)), min(total, math.floor(upper))
    if count is not None:
        first, last = max(first, count), min(last, count)
    candidates = [first, last] if first <= last else None
    status = "inconsistent"
    if candidates:
        interior = max(first, math.floor(lower) + 1) <= min(last, math.ceil(upper) - 1)
        status = "compatible" if interior else "rounding_dependent"
    return dict(status=status, percent=percent, denominator=total, reported_count=count,
                possible_count_range=candidates)


def normal_tail(z, tail):
    if tail == "two":
        return math.erfc(abs(z) / math.sqrt(2))
    signed_z = z if tail == "upper" else -z
    return math.erfc(signed_z / math.sqrt(2)) / 2


def check_z(z_text, p_text, relation, tail):
    z, z_half = reported_number(z_text)
    p, p_half = reported_number(p_text)
    if not 0 <= p <= 1:
        raise ValueError("P must be within 0 and 1.")
    if abs(z) + z_half > 37 or min(z_half, p_half) < Fraction(1, 2 * 10**12):
        raise ValueError("Precision or Z magnitude exceeds the supported numerical range.")
    bounds = [float(z - z_half), float(z + z_half)]
    values = [normal_tail(bound, tail) for bound in bounds]
    if tail == "two" and bounds[0] <= 0 <= bounds[1]:
        values.append(1.0)
    low, high = min(values), max(values)
    if relation == "eq":
        lower, upper = float(max(0, p - p_half)), float(min(1, p + p_half))
        possible, certain = high >= lower and low <= upper, lower <= low and high <= upper
    elif relation in ("lt", "le"):
        # A finite normal statistic has a strictly positive tail probability.
        possible = p > 0 and (low < float(p) if relation == "lt" else low <= float(p))
        certain = p > 0 and (high < float(p) if relation == "lt" else high <= float(p))
        if p == 1 and tail != "two":
            possible = certain = True
    else:
        possible = high > float(p) if relation == "gt" else high >= float(p)
        certain = low > float(p) if relation == "gt" else low >= float(p)
        if p == 1 and tail != "two":
            possible = certain = False
    status = "compatible" if certain else "rounding_dependent" if possible else "inconsistent"
    return dict(status=status, z=z_text, reported_p=p_text, relation=relation, tail=tail,
                recomputed_p=normal_tail(float(z), tail), possible_p_range=[low, high])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="check", required=True)
    percent = commands.add_parser("percent", help="Unweighted count as a percentage")
    percent.add_argument("percent", help="Printed percentage without the percent sign")
    percent.add_argument("denominator", type=int)
    percent.add_argument("--count", type=int, help="Printed event count, when available")
    z_test = commands.add_parser("z", help="Unadjusted standard-normal Z test")
    z_test.add_argument("z", help="Printed signed Z statistic")
    z_test.add_argument("p", help="Printed P value or inequality threshold")
    z_test.add_argument("--relation", choices=["eq", "lt", "le", "gt", "ge"], required=True)
    z_test.add_argument("--tail", choices=["two", "lower", "upper"], required=True)
    for command in (percent, z_test):
        command.add_argument("--source", help="Page, table, row or paragraph from the manuscript")
    args = parser.parse_args()
    try:
        if args.check == "percent":
            result = check_percent(args.percent, args.denominator, args.count)
        else:
            result = check_z(args.z, args.p, args.relation, args.tail)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(dict(check=args.check, source=args.source, **result), ensure_ascii=True))


if __name__ == "__main__":
    main()
