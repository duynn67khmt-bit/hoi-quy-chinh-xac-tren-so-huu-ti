"""Command line: python -m rational_regression data.csv --mode linear|poly [--degree N]

CSV format: a header row, then numeric rows. The LAST column is y.
  linear: every other column is a feature x1, x2, ...
  poly:   the FIRST column is x.
Values may be integers, decimals ("0.1") or fractions ("3/4").
"""

import argparse
import csv

from .regression import (
    fit_linear,
    fit_polynomial,
    format_model,
    predict,
    predict_polynomial,
    r_squared,
    sse,
)


def _fail(message):
    raise ValueError(message)


def read_csv(path):
    """Return (header, data rows). Blank lines are skipped, a row of the wrong width is an error."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        rows = [(reader.line_num, row) for row in filter(any, reader)]
    len(rows) > 1 or _fail(f"{path}: expected a header row and at least one data row")
    _, header = rows[0]
    for line, row in rows[1:]:
        len(row) == len(header) or _fail(f"{path}, line {line}: expected {len(header)} columns, got {len(row)}")
    return header, [row for _, row in rows[1:]]


def run_linear(header, data, degree):
    features = [row[:-1] for row in data]
    y = [row[-1] for row in data]
    beta = fit_linear(features, y)
    y_hat = [predict(beta, row) for row in features]
    return beta, header[:-1], y, y_hat


def run_poly(header, data, degree):
    xs = [row[0] for row in data]
    y = [row[-1] for row in data]
    beta = fit_polynomial(xs, y, degree)
    y_hat = [predict_polynomial(beta, x) for x in xs]
    names = [f"{header[0]}^{p}" for p in range(1, degree + 1)]
    return beta, names, y, y_hat


# Two parallel lists instead of a dict (project rule: no hash maps).
MODE_NAMES = ["linear", "poly"]
MODE_RUNS = [run_linear, run_poly]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Exact least-squares regression over the rationals.")
    parser.add_argument("csv", help="input CSV file (last column is y)")
    parser.add_argument("--mode", choices=MODE_NAMES, default="linear")
    parser.add_argument("--degree", type=int, default=1, help="polynomial degree (poly mode)")
    args = parser.parse_args(argv)

    try:
        header, data = read_csv(args.csv)
        beta, names, y, y_hat = MODE_RUNS[MODE_NAMES.index(args.mode)](header, data, args.degree)
    except (OSError, ValueError) as error:   # SingularMatrixError is a ValueError
        raise SystemExit(f"error: {error}") from None

    print(format_model(beta, names))
    print("coefficients:")
    for name, b in zip(["intercept"] + list(names), beta):
        print(f"  {name} = {b}")
    print(f"SSE = {sse(y, y_hat)}")
    print(f"R^2 = {r_squared(y, y_hat)}")
