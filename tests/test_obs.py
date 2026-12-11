"""
Pins for datasets/obs.py (ObsSFH, contiguous_edges) and the Massana+2022 reader.

The Massana table is author-supplied and NOT committed (permission pending), so the reader
tests skip on any clone without datasets/data/massana2022/. The container tests always run.
"""

import numpy as np
import pytest

from amms.core.datasets import massana2022
from amms.core.datasets.obs import ObsSFH, contiguous_edges

# ---------------------------------------------------------------- contiguous_edges


def test_contiguous_edges_absorbs_float_noise_from_published_tables():
    # the Ruiz-Lara files carry edges like 0.0700000000001 / 0.0799999999999
    lo = np.array([0.03, 0.06, 0.0700000000001])
    hi = np.array([0.06, 0.0700000000001, 0.0799999999999])
    np.testing.assert_array_equal(
        contiguous_edges(lo, hi), [0.03, 0.06, 0.0700000000001, 0.0799999999999]
    )


@pytest.mark.parametrize(
    "lo, hi",
    [([0.0, 0.2], [0.1, 0.3]), ([0.0, 0.05], [0.1, 0.3])],  # gap, overlap
    ids=["gap", "overlap"],
)
def test_contiguous_edges_refuses_gaps_and_overlaps(lo, hi):
    with pytest.raises(ValueError, match="contiguous"):
        contiguous_edges(np.array(lo), np.array(hi))


# ---------------------------------------------------------------- ObsSFH


def _sfh(edges, n=None):
    n = len(edges) - 1 if n is None else n
    v = np.ones(n)
    return ObsSFH(np.asarray(edges, dtype=float), v, v, v, source="test", region="test")


def test_obssfh_accepts_consistent_shapes():
    s = _sfh([0.0, 0.1, 0.3])
    assert s.sigma_sfr_msun_yr_kpc2.shape == (2,)


def test_obssfh_refuses_non_increasing_edges():
    with pytest.raises(ValueError, match="increase"):
        _sfh([0.0, 0.2, 0.1])


def test_obssfh_refuses_one_value_per_edge_instead_of_per_bin():
    # the off-by-one a table reader would make by passing n+1 values
    with pytest.raises(ValueError, match="one value per bin"):
        _sfh([0.0, 0.1, 0.3], n=3)


# ---------------------------------------------------------------- Massana+2022 reader

needs_massana = pytest.mark.skipif(
    not massana2022.sfh_path().is_file(),
    reason="Massana+2022 table not present (author-supplied, not committed)",
)


@needs_massana
def test_massana_bins_span_the_table():
    s = massana2022.load_sfh()
    e = s.lookback_edges_gyr
    assert e.size == 127  # 126 rows
    assert e[0] == pytest.approx(0.03)
    assert e[-1] == pytest.approx(13.9)


@needs_massana
def test_massana_first_row_pins_unit_factor_and_column_order():
    # file row 1: 0.030 0.060 | mean 3.790 | high 4.288 | low 3.292  [1e-9 Msun/yr/pc^2]
    # x1e-3 -> Msun/yr/kpc^2. A swapped high/low unpack would put 4.288 in lo.
    s = massana2022.load_sfh()
    assert s.sigma_sfr_msun_yr_kpc2[0] == pytest.approx(3.790e-3)
    assert s.lo_msun_yr_kpc2[0] == pytest.approx(3.292e-3)
    assert s.hi_msun_yr_kpc2[0] == pytest.approx(4.288e-3)


@needs_massana
def test_massana_band_brackets_the_mean_everywhere():
    s = massana2022.load_sfh()
    assert np.all(s.lo_msun_yr_kpc2 <= s.sigma_sfr_msun_yr_kpc2)
    assert np.all(s.sigma_sfr_msun_yr_kpc2 <= s.hi_msun_yr_kpc2)
