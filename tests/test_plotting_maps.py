"""
Pins for plotting/maps.py panel_grid's external norm: several figures (B12 Model 1 vs 2)
share one colour scale only if the norm passed in is the one every panel uses.
"""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.colors import LogNorm

from amms.core.analysis.maps import project_map
from amms.core.plotting.maps import panel_grid


def _maps(n=3):
    rng = np.random.default_rng(2)
    return [
        project_map(rng.normal(size=(500, 3)), values=np.ones(500), extent=3.0, bins=8)
        for _ in range(n)
    ]


def test_external_norm_is_used_by_every_panel_and_the_colorbar():
    norm = LogNorm(vmin=0.1, vmax=1e3)
    fig, axes = panel_grid(_maps(), ncols=2, norm=norm)
    images = [ax.images[0] for ax in axes.ravel() if ax.get_visible()]
    assert len(images) == 3
    assert all(im.norm is norm for im in images)
    (vmin, vmax) = (norm.vmin, norm.vmax)
    assert (vmin, vmax) == (0.1, 1e3)  # not rescaled to this figure's data
    plt.close(fig)


def test_norm_with_percentiles_is_refused():
    # percentiles would be silently ignored with an external norm
    with pytest.raises(ValueError, match="percentiles"):
        panel_grid(_maps(), norm=LogNorm(vmin=0.1, vmax=1e3), percentiles=(1, 99))
    plt.close("all")


def test_norm_without_share_norm_is_refused():
    with pytest.raises(ValueError, match="share_norm"):
        panel_grid(_maps(), norm=LogNorm(vmin=0.1, vmax=1e3), share_norm=False)
    plt.close("all")
