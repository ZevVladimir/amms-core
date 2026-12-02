"""
Pins for analysis/sky.py window/grid helpers: sides are in true angular degrees, so the lon
span grows by 1/cos(lat_c).

sky.py imports astropy at module level, so these skip where the `sky` extra is not installed
(the laptop venv), even though sky_window itself needs only numpy.
"""

import numpy as np
import pytest

pytest.importorskip("astropy")

from amms.core.analysis.sky import sky_bins, sky_window


def test_window_at_equator_has_equal_spans():
    (lon0, lon1), (lat0, lat1) = sky_window(30.0, 0.0, 5.0, 5.0)
    assert (lon0, lon1) == pytest.approx((25.0, 35.0))
    assert (lat0, lat1) == pytest.approx((-5.0, 5.0))


@pytest.mark.parametrize("lat_c", [60.0, -60.0])
def test_window_at_60_deg_doubles_the_lon_span(lat_c):
    (lon0, lon1), (lat0, lat1) = sky_window(80.0, lat_c, 4.0, 3.0)
    assert lon1 - lon0 == pytest.approx(16.0)  # 2 * 4 / cos(60)
    assert (lon0 + lon1) / 2 == pytest.approx(80.0)
    assert (lat0, lat1) == pytest.approx((lat_c - 3.0, lat_c + 3.0))


def test_window_and_bins_give_square_pixels_on_the_sky():
    lon_r, lat_r = sky_window(80.0, -69.0, 8.0, 8.0)
    nx, ny = sky_bins(lon_r, lat_r, 0.5)
    assert (nx, ny) == (32, 32)
    dlon_true = (lon_r[1] - lon_r[0]) / nx * np.cos(np.radians(-69.0))
    assert dlon_true == pytest.approx((lat_r[1] - lat_r[0]) / ny)
