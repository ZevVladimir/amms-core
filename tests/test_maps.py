"""
Pins for analysis/maps.py lon/lat binning.

per_area on a lon/lat grid must divide by the pixel's solid angle,
dlon * (sin lat_hi - sin lat_lo), not the flat dlon * dlat (which drops cos(lat): ~0.36 at
the LMC). Pixels here are deliberately NOT 1 deg x 1 deg: a 1x1 pixel has dlon*dlat = 1, so a
leftover flat division would hide (the double-division bug of 2026-12-02 did exactly that).
"""

import numpy as np
import pytest

from amms.core.analysis.maps import project_lonlat

LON = (40.0, 80.0)
LAT = (-77.0, -60.0)  # the old LMC RA/Dec window: cos(lat) runs 0.22 -> 0.50
N = 400_000


def _uniform_band(n=N, seed=3):
    # uniform on the sphere: uniform in lon and in sin(lat)
    rng = np.random.default_rng(seed)
    s0, s1 = np.sin(np.radians(LAT))
    lat = np.degrees(np.arcsin(rng.uniform(s0, s1, n)))
    return rng.uniform(*LON, n), lat


def _band_area_deg2():
    s0, s1 = np.sin(np.radians(LAT))
    return np.radians(LON[1] - LON[0]) * (s1 - s0) * np.degrees(1.0) ** 2


def _row_areas_deg2(ny, nx):
    lat_e = np.radians(np.linspace(*LAT, ny + 1))
    return np.radians((LON[1] - LON[0]) / nx) * np.diff(np.sin(lat_e)) * np.degrees(1.0) ** 2


@pytest.mark.parametrize("bins", [(80, 34), (20, 34), (40, 17)])  # 0.5x0.5, 2x0.5, 1x1 deg
def test_uniform_sky_gives_flat_map_at_true_density(bins):
    lon, lat = _uniform_band()
    m = project_lonlat(
        lon, lat, values=np.ones(N), lon_range=LON, lat_range=LAT, bins=bins, per_area=True
    )
    expected = N / _band_area_deg2()
    # each row averages >= 10k points -> ~1% noise; a flat-area division is off by 2x
    # between the southern and northern rows, so 4% catches it
    np.testing.assert_allclose(m.values.mean(axis=1), expected, rtol=0.04)


def test_per_area_values_times_solid_angle_recover_the_total():
    lon, lat = _uniform_band()
    w = np.random.default_rng(5).uniform(0.5, 2.0, N)
    ny, nx = 34, 80
    m = project_lonlat(
        lon, lat, values=w, lon_range=LON, lat_range=LAT, bins=(nx, ny), per_area=True
    )
    total = (m.values * _row_areas_deg2(ny, nx)[:, None]).sum()
    assert total == pytest.approx(w.sum(), rel=1e-10)


def test_counts_are_not_area_normalised():
    lon, lat = _uniform_band(n=1000)
    m = project_lonlat(
        lon, lat, values=np.ones(1000), lon_range=LON, lat_range=LAT, bins=(80, 34), per_area=True
    )
    assert m.counts.sum() == 1000


def test_per_area_refuses_non_sum_reduce():
    lon, lat = _uniform_band(n=100)
    with pytest.raises(ValueError, match="per_area"):
        project_lonlat(
            lon,
            lat,
            values=np.ones(100),
            lon_range=LON,
            lat_range=LAT,
            bins=(8, 4),
            reduce="mean",
            per_area=True,
        )
