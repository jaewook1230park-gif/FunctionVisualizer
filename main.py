"""FunctionVision: plot math functions interactively with Streamlit.

Run with:  streamlit run main.py
"""

from __future__ import annotations

import re

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

X = sp.Symbol("x")

# The only names an expression may use. Anything else is rejected before parsing.
ALLOWED_NAMES = {
    "x": X,
    "pi": sp.pi,
    "e": sp.E,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,  # natural logarithm
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "Abs": sp.Abs,
}

TRANSFORMS = standard_transformations + (
    implicit_multiplication_application,  # lets "2x" and "x sin(x)" work
    convert_xor,  # lets "x^2" mean x squared
)

SAFE_CHARS = re.compile(r"^[0-9A-Za-z_+\-*/^().\s]+$")
PREFIX = re.compile(r"^\s*(?:y|f\(x\))\s*=\s*", re.IGNORECASE)
MAX_LENGTH = 200
MAX_ABS_Y = 1e6

DEFAULT_FUNCTIONS = "x * sin(x)\nx^2 / 10 - 3"


def parse_function(text: str) -> sp.Expr:
    """Turn text such as 'sin(x) * x^2' into a SymPy expression in x.

    Raises ValueError with a readable message if the text is not valid.
    """
    text = PREFIX.sub("", text).strip()
    if not text:
        raise ValueError("Enter a function of x, like sin(x).")
    if len(text) > MAX_LENGTH:
        raise ValueError(f"Keep functions under {MAX_LENGTH} characters.")
    if not SAFE_CHARS.match(text):
        raise ValueError("Use only numbers, x, operators and the supported functions.")
    for name in re.findall(r"[A-Za-z_]+", text):
        if name not in ALLOWED_NAMES:
            raise ValueError(f'Unknown name "{name}".')

    try:
        expr = parse_expr(text, local_dict=ALLOWED_NAMES, transformations=TRANSFORMS)
    except Exception:  # SymPy and the tokenizer raise many different error types
        raise ValueError("Could not read this expression. Check the syntax.") from None

    if not isinstance(expr, sp.Expr):
        raise ValueError("This is not a function of x.")
    if expr.free_symbols - {X}:
        raise ValueError("Only the variable x is supported.")
    return expr


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------


def evaluate(expr: sp.Expr, xs: np.ndarray) -> np.ndarray:
    """Evaluate expr at every x. Invalid or huge values become NaN."""
    fn = sp.lambdify(X, expr, modules="numpy")
    with np.errstate(all="ignore"):
        raw = np.asarray(fn(xs))
    if np.iscomplexobj(raw):
        raw = np.where(np.abs(raw.imag) < 1e-12, raw.real, np.nan)
    ys = np.broadcast_to(raw.astype(float), xs.shape).copy()
    ys[~np.isfinite(ys)] = np.nan
    ys[np.abs(ys) > MAX_ABS_Y] = np.nan
    return _break_asymptotes(ys)


def _break_asymptotes(ys: np.ndarray) -> np.ndarray:
    """Insert gaps where a curve shoots from one side of infinity to the other,
    so functions like tan(x) do not draw a vertical line across the graph."""
    finite = ys[np.isfinite(ys)]
    if finite.size < 3:
        return ys
    lo, hi = np.percentile(finite, [5, 95])
    threshold = 5 * max(hi - lo, 1.0)
    with np.errstate(invalid="ignore"):
        jump = np.abs(np.diff(ys)) > threshold
        flips = np.sign(ys[:-1]) != np.sign(ys[1:])
    ys[1:][jump & flips] = np.nan
    return ys


def fit_y_range(curves: list[np.ndarray]) -> tuple[float, float]:
    """Pick a y range that shows the interesting part of every curve."""
    values = np.concatenate([c[np.isfinite(c)] for c in curves]) if curves else np.array([])
    if values.size == 0:
        return -1.0, 1.0
    lo, hi = np.percentile(values, [2, 98])
    if hi - lo < 1e-9:
        lo, hi = lo - 1, hi + 1
    pad = (hi - lo) * 0.12
    return float(lo - pad), float(hi + pad)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------


def main() -> None:
    st.set_page_config(page_title="FunctionVision", page_icon="📈", layout="wide")

    st.title("📈 Visual Function")
    st.caption("Type a function of x. See its shape.")

    with st.sidebar:
        st.header("Settings")
        x_min = st.number_input("x min", value=-10.0)
        x_max = st.number_input("x max", value=10.0)
        n_points = st.slider("Sample points", min_value=200, max_value=5000, value=1000, step=100)
        auto_y = st.checkbox("Auto-fit y-axis", value=True)
        y_min, y_max = -10.0, 10.0
        if not auto_y:
            y_min = st.number_input("y min", value=-10.0)
            y_max = st.number_input("y max", value=10.0)

    # A form with a submit button, so phones and tablets (no Ctrl or Enter key)
    # can apply the text by tapping Plot.
    with st.form("functions_form", border=False):
        text = st.text_area(
            "Functions (one per line)",
            value=DEFAULT_FUNCTIONS,
            height=120,
            help="Use x as the variable. Example: sin(x) * x^2",
        )
        st.form_submit_button("Plot", type="primary", width="stretch")

    with st.expander("Supported syntax"):
        st.markdown(
            """
| You type | Meaning |
| --- | --- |
| `x^2` or `x**2` | x squared |
| `2x`, `x sin(x)` | Multiplication can be implied |
| `sin(x)`, `cos(x)`, `tan(x)` | Trigonometric functions |
| `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh` | Inverse and hyperbolic functions |
| `exp(x)` | e to the power of x |
| `log(x)` or `ln(x)` | Natural logarithm |
| `sqrt(x)` | Square root |
| `abs(x)` | Absolute value |
| `pi`, `e` | Constants |
"""
        )

    if x_min >= x_max:
        st.error("x min must be smaller than x max.")
        st.stop()
    if not auto_y and y_min >= y_max:
        st.error("y min must be smaller than y max.")
        st.stop()

    xs = np.linspace(x_min, x_max, n_points)
    names: list[str] = []
    curves: list[np.ndarray] = []

    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            curves.append(evaluate(parse_function(line), xs))
            names.append(line.strip())
        except ValueError as error:
            st.error(f"Line {number}: {error}")

    if not curves:
        st.info("Enter a function above to start plotting.")
        return

    fig = go.Figure()
    for name, ys in zip(names, curves):
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, connectgaps=False))

    y_range = fit_y_range(curves) if auto_y else (y_min, y_max)
    fig.update_layout(
        height=560,
        margin=dict(l=10, r=10, t=10, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis_title="x",
        yaxis_title="y",
    )
    fig.update_yaxes(range=list(y_range), zeroline=True)
    fig.update_xaxes(zeroline=True)

    st.plotly_chart(fig, width="stretch")


main()
