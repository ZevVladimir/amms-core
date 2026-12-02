"""
Pins for analysis/sfr.py age slicing: every star lands in exactly one slice, edges belong to
the upper bin ([lo, hi)), and the rate in a slice is mass / dt.
"""

import numpy as np
import pytest

from amms.core.analysis.sfr import (
    sfr_age_slices,
    sfr_map_from_young_stars,
    sfr_sky_map_from_young_stars,
)

MAZZI2021_EDGES_GYR = (
    np.array([0.0, 3.98, 7.94, 15.8, 31.6, 63.1, 126.0, 251.0, 398.0, 631.0, 955.0]) / 1e3
)


@pytest.mark.parametrize(
    "edges",
    [MAZZI2021_EDGES_GYR, np.linspace(0.0, 0.964, 97)],  # Mazzi+2021; 10 Myr-ish lookback grid
    ids=["mazzi2021", "linspace"],
)
def test_star_on_an_edge_is_counted_once_in_the_upper_slice(edges):
    # one star exactly on every interior edge. The slice test is lo <= age < lo + (hi - lo);
    # if lo + (hi - lo) != hi in floating point, an edge star is counted twice or not at all
    age = edges[1:-1].copy()
    pos = np.zeros((age.size, 3))
    maps = sfr_age_slices(
        sfr_map_from_young_stars,
        pos,
        mass=np.ones(age.size),
        age=age,
        edges_gyr=edges,
        extent=1.0,
        bins=2,
    )
    n = [m.meta["n_young"] for m in maps]
    assert n == [0] + [1] * age.size


def test_slices_partition_the_stars_inside_the_edges():
    rng = np.random.default_rng(11)
    age = rng.uniform(-0.01, 1.1, 5000)  # some outside [0, 0.955) on both sides
    pos = rng.normal(size=(age.size, 3))
    maps = sfr_age_slices(
        sfr_map_from_young_stars,
        pos,
        mass=np.ones(age.size),
        age=age,
        edges_gyr=MAZZI2021_EDGES_GYR,
        extent=50.0,
        bins=4,
    )
    inside = (age >= MAZZI2021_EDGES_GYR[0]) & (age < MAZZI2021_EDGES_GYR[-1])
    assert sum(m.meta["n_young"] for m in maps) == int(inside.sum())


def test_slice_meta_and_rate_match_its_bin():
    # 3 stars of 1e4 Msun in the 63.1-126 Myr slice -> 3e4 Msun / 62.9 Myr
    edges = MAZZI2021_EDGES_GYR
    age = np.array([0.07, 0.08, 0.1])
    maps = sfr_age_slices(
        sfr_map_from_young_stars,
        np.zeros((3, 3)),
        mass=np.full(3, 1e4),
        age=age,
        edges_gyr=edges,
        extent=1.0,
        bins=1,
    )
    m = maps[5]
    assert m.meta["age_min_gyr"] == pytest.approx(0.0631)
    assert m.meta["dt_gyr"] == pytest.approx(0.0629)
    area = 2.0 * 2.0  # extent=1 -> one 2x2 kpc pixel
    assert m.values.sum() * area == pytest.approx(3e4 / 0.0629e9)


def test_sky_estimator_goes_through_the_same_slicing():
    lon = np.array([60.0, 61.0])
    lat = np.array([-68.0, -69.0])
    maps = sfr_age_slices(
        sfr_sky_map_from_young_stars,
        lon,
        lat,
        mass=np.ones(2),
        age=np.array([0.005, 0.2]),
        edges_gyr=MAZZI2021_EDGES_GYR,
        lon_range=(40.0, 80.0),
        lat_range=(-77.0, -60.0),
        bins=(8, 4),
    )
    assert [m.meta["n_young"] for m in maps] == [0, 1, 0, 0, 0, 0, 1, 0, 0, 0]
