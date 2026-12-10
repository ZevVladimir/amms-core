"""
Pins for analysis/sfr.py age slicing: every star lands in exactly one slice, edges belong to
the upper bin ([lo, hi)), and the rate in a slice is mass / dt.
"""

import numpy as np
import pytest

from amms.core.analysis.sfr import (
    nstar_sky_map_from_young_stars,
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


# Number-density sky map: same selection and solid angle as the SFR sky map, weights = 1
SKY = {"lon_range": (40.0, 80.0), "lat_range": (-77.0, -60.0), "bins": (8, 4)}  # 5 x 4.25 deg


def _sky_stars(n=3000, seed=7):
    rng = np.random.default_rng(seed)
    return rng.uniform(40.0, 80.0, n), rng.uniform(-77.0, -60.0, n), rng.uniform(0.0, 1.0, n)


def test_nstar_map_is_the_sfr_map_rescaled_per_slice_for_equal_mass_stars():
    # N/deg^2 = Sigma_SFR * dt*1e9 / m for equal-mass particles: same image, per-slice constant.
    # Goes through sfr_age_slices so the call signature compatibility is pinned too
    lon, lat, age = _sky_stars()
    m_p = 1831.48  # B12 star particle mass
    kw = dict(mass=np.full(lon.size, m_p), age=age, edges_gyr=MAZZI2021_EDGES_GYR, **SKY)
    sfr = sfr_age_slices(sfr_sky_map_from_young_stars, lon, lat, **kw)
    nst = sfr_age_slices(nstar_sky_map_from_young_stars, lon, lat, **kw)
    for s, n in zip(sfr, nst, strict=True):
        np.testing.assert_array_equal(n.counts, s.counts)
        np.testing.assert_allclose(n.values * m_p / (n.meta["dt_gyr"] * 1e9), s.values, rtol=1e-12)
        assert n.meta["n_young"] == s.meta["n_young"]
        assert n.meta["estimator"] == "count"


def test_nstar_map_ignores_mass():
    # mass is accepted only for the sfr_age_slices calling convention; it must not weight
    lon, lat, age = _sky_stars(n=500)
    a = nstar_sky_map_from_young_stars(lon, lat, np.ones(500), age, dt=0.5, **SKY)
    w = np.random.default_rng(1).uniform(1.0, 1e4, 500)
    b = nstar_sky_map_from_young_stars(lon, lat, w, age, dt=0.5, **SKY)
    np.testing.assert_array_equal(a.values, b.values)


@pytest.mark.parametrize(
    "estimator", [sfr_sky_map_from_young_stars, nstar_sky_map_from_young_stars]
)
def test_sky_age_window_is_half_open(estimator):
    # [age_min, age_min + dt): 0.25 and 0.75 are exact in binary, so this tests the
    # comparison operators, not floating-point rounding
    age = np.array([0.25, 0.75])
    m = estimator(
        np.array([60.0, 60.0]),
        np.array([-68.0, -68.0]),
        np.ones(2),
        age,
        dt=0.5,
        age_min=0.25,
        **SKY,
    )
    assert m.meta["n_young"] == 1  # the star at age_min is in, the one at age_min + dt is out


def test_nstar_single_star_density_is_one_over_exact_pixel_solid_angle():
    # one star in a 5 x 4.25 deg pixel near Dec -69: value = 1 / (dlon * |d sin(dec)|) in deg^-2.
    # The flat dlon*dlat = 21.25 deg^2 would be ~2.8x too small an area here
    m = nstar_sky_map_from_young_stars(
        np.array([61.0]), np.array([-69.0]), np.ones(1), np.array([0.01]), dt=0.1, **SKY
    )
    iy, ix = np.argwhere(m.counts == 1)[0]
    lat_e = np.radians(np.linspace(*SKY["lat_range"], SKY["bins"][1] + 1))
    dlon = np.radians((SKY["lon_range"][1] - SKY["lon_range"][0]) / SKY["bins"][0])
    area_deg2 = dlon * abs(np.sin(lat_e[iy + 1]) - np.sin(lat_e[iy])) * np.degrees(1.0) ** 2
    assert m.values[iy, ix] == pytest.approx(1.0 / area_deg2, rel=1e-12)
    assert np.nansum(m.values) == pytest.approx(m.values[iy, ix])  # nothing leaks elsewhere
