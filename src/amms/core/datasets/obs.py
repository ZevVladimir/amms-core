"""
Containers for observational comparison data.
One container per observable
Readers live in per-paper modules (datasets/<paper>.py)
This is to avoid having to account for each source's quirks and return consistent results in canonical units (kpc, Msun, Gyr)
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

__all__ = ["ObsSFH", "contiguous_edges"]


def contiguous_edges(lo: np.ndarray, hi: np.ndarray, atol: float = 1e-9) -> np.ndarray:
    """
    (n,) bin lower/upper columns -> (n+1,) edges
    Refuses gaps or overlaps
    atol absorbs any possible float noise in the data
    """
    lo, hi = np.asarray(lo, dtype=float), np.asarray(hi, dtype=float)
    if not np.allclose(lo[1:], hi[:-1], rtol=0.0, atol=atol):
        raise ValueError("bins are not contiguous")
    return np.append(lo, hi[-1])


@dataclass(frozen=True)
class ObsSFH:
    """
    The star formation history vs lookback time
    lo/hi are absolute band values (not offesets from the mean)
    """

    lookback_edges_gyr: np.ndarray  # (n+1,) monotonically increasing
    sigma_sfr_msun_yr_kpc2: np.ndarray  # (n,)
    lo_msun_yr_kpc2: np.ndarray
    hi_msun_yr_kpc2: np.ndarray
    source: str
    region: str
    meta: dict = field(default_factory=dict)

    def __post_init__(self):
        e = np.asarray(self.lookback_edges_gyr)
        if np.any(np.diff(e) <= 0):
            raise ValueError("lookback edges must increase")
        for name in ("sigma_sfr_msun_yr_kpc2", "lo_msun_yr_kpc2", "hi_msun_yr_kpc2"):
            if np.shape(getattr(self, name)) != (e.size - 1,):
                raise ValueError(f"{name} must have one value per bin")
