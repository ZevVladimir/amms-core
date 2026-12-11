"""
Strong-scaling arithmetic on cumulative wall time, compared at matched simulation times
Parsing is done with codes.arepo.read_cpu_series()

C(t) = cumulative 'total' wall [s] at sim time t, interpolated between logged steps
    (cpu.txt logs every step, so the error is under one step's cost)
C(0) is the initial cost, so a window starting at 0 excludes init:
    init doesn't scale (n0047 2315s vs n0094 186s) and distorts short windows
"""

from __future__ import annotations

import numpy as np

__all__ = ["core_hours_per_gyr", "efficiency", "wall_between"]


def wall_between(time: np.ndarray, cum_s: np.ndarray, t0: float, t1: float) -> float:
    """
    The wall time [s] to advance from sim time t0 -> t1 (in code units)
    Raises outside what the run logged
    """
    if not time[0] <= t0 <= t1 <= time[-1]:
        raise ValueError(f"window {t0}-{t1} outside the logged {time[0]}-{time[-1]}")
    c0, c1 = np.interp([t0, t1], time, cum_s)
    return float(c1 - c0)


def efficiency(wall_ref: float, n_ref: int, wall: float, n: int) -> float:
    """
    Calculates: E = (T_ref * N_ref) / (T * N)
    If E = 1 then perfect strong scaling
    Should only be used for the same machine comparison
    """
    return wall_ref * n_ref / (wall * n)


def core_hours_per_gyr(wall_s: float, ntask: int, span_gyr: float) -> float:
    return wall_s * ntask / 3600 / span_gyr
