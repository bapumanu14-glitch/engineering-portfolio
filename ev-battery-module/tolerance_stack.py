"""Radial clearance stack-up between a 21700 cell and its pocket.

Revision A used a 21.0 mm pocket for a 21.0 mm nominal cell, i.e. zero nominal
clearance. This script checks worst case, RSS and a Monte Carlo estimate for
any pocket diameter.
"""
import math as m
import numpy as np

D_CELL = 21.0      # nominal cell diameter, mm
T_CELL = 0.10      # cell diameter tolerance, one-sided max oversize, mm
T_POCKET = 0.05    # pocket diameter tolerance, +/- mm
T_POS = 0.05       # pocket position tolerance, mm


def check(d_pocket, n_trials=10_000, seed=42):
    c_nom = (d_pocket - D_CELL) / 2                      # nominal radial clearance
    worst = c_nom - (T_CELL + T_POCKET) / 2 - T_POS      # worst-case radial clearance
    rss = c_nom - m.sqrt((T_CELL / 2) ** 2 + (T_POCKET / 2) ** 2 + T_POS ** 2)

    rng = np.random.default_rng(seed)
    cell = rng.normal(0, T_CELL / 3, n_trials)
    pocket = rng.normal(0, T_POCKET / 3, n_trials)
    pos = rng.normal(0, T_POS / 3, n_trials)
    clearance = c_nom - (cell - pocket) / 2 - np.abs(pos)
    fail = np.mean(clearance <= 0) * 100
    return c_nom, worst, rss, fail


if __name__ == "__main__":
    print(f"{'pocket':>8} {'nominal':>8} {'worst':>8} {'RSS':>8} {'MC fail %':>10} {'web':>6}")
    for d in (21.0, 21.2, 21.4, 21.6):
        c, w, r, f = check(d)
        print(f"{d:8.1f} {c:8.3f} {w:8.3f} {r:8.3f} {f:10.2f} {23 - d:6.1f}")
