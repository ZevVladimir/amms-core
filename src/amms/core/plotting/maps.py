"""
Renders the Map2D map objects produced from (src/amms/core/analysis/maps.py)
Labels and units come from the map not the caller
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm, Normalize

from amms.core.analysis.maps import Map2D

__all__ = ["panel_grid", "shared_norm", "show_map"]


def _finite_range(data: np.ndarray, log: bool) -> tuple[float, float] | tuple[None, None]:
    d = data[np.isfinite(data)]
    if log:
        d = d[d > 0]
    return (float(d.min()), float(d.max())) if d.size else (None, None)


def shared_norm(maps, *, log=True, min_counts=1, percentiles=None):
    """
    Creates one norm for multiple maps allowing for multiple panels to be compared

    percentiles=(1,99) clips outliers
    """
    pool = []
    for m in maps:
        d = m.masked(min_counts).ravel()
        d = d[np.isfinite(d)]
        pool.append(d[d > 0] if log else d)

    pool = np.concatenate(pool) if pool else np.array([])

    if not pool.size:
        return LogNorm() if log else Normalize()

    if percentiles is None:
        vmin, vmax = float(pool.min()), float(pool.max())
    else:
        vmin, vmax = (float(v) for v in np.percentile(pool, percentiles))

    return LogNorm(vmin=vmin, vmax=vmax) if log else Normalize(vmin=vmin, vmax=vmax)


def show_map(
    m: Map2D,
    ax: plt.Axes | None = None,
    *,
    norm=None,
    log: bool = True,
    min_counts: int = 1,
    cmap: str | None = None,
    vmin: float | None = None,
    vmax: float | None = None,
    cbar: bool = True,
    label: str | None = None,
    title: str | None = None,
    titlefontsize: float | None = None,
    axislabelfontsize: float | None = None,
    ticklabelfontsize: float | None = None,
    cbarlabelfontsize: float | None = None,
    cbarticklabelfontsize: float | None = None,
    aspect: float | str = "equal",
):
    if ax is None:
        _, ax = plt.subplots(constrained_layout=True)

    data = m.masked(min_counts)

    # Caller-supplied norm allows for multiple panels to share the same scale
    if norm is None:
        lo, hi = _finite_range(data, log)
        vmin = lo if vmin is None else vmin
        vmax = hi if vmax is None else vmax
        norm = LogNorm(vmin=lo, vmax=hi) if log else Normalize(vmin=lo, vmax=hi)
    elif vmin is not None or vmax is not None:
        raise ValueError("pass either norm or vmin/vmax not both")

    # interpolation = "nearest" means that the map isn't smoothed like the default does
    # aspect handled below via set_box_aspect -- imshow's own aspect=<non-auto> shrinks the
    # Axes box via a path (Axes.apply_aspect) that make_axes_locatable's colorbar divider
    # doesn't track, leaving a gap between the image and the colorbar
    im = ax.imshow(
        data,
        origin="lower",
        extent=m.extent,
        norm=norm,
        cmap=cmap,
        aspect="auto",
        interpolation="nearest",
    )
    if aspect != "auto":
        x0, x1, y0, y1 = m.extent
        data_aspect = 1.0 if aspect == "equal" else float(aspect)
        ax.set_box_aspect(abs(y1 - y0) / abs(x1 - x0) * data_aspect)

    ax.tick_params(direction="in", labelsize=ticklabelfontsize)

    ax.set_xlabel(
        m.axis_labels[0] if m.axis_labels else f"{m.axes[0]} [kpc]", fontsize=axislabelfontsize
    )
    ax.set_ylabel(
        m.axis_labels[1] if m.axis_labels else f"{m.axes[1]} [kpc]", fontsize=axislabelfontsize
    )

    if title is not None:
        ax.set_title(title, fontsize=titlefontsize)

    if m.invert_x:
        ax.invert_xaxis()
    if m.invert_y:
        ax.invert_yaxis()

    if cbar:
        cb = ax.figure.colorbar(im, ax=ax)
        cb.ax.tick_params(labelsize=cbarticklabelfontsize)
        cb.set_label(
            label if label is not None else rf"{m.quantity} [{m.unit}]", fontsize=cbarlabelfontsize
        )
    return im


def panel_grid(
    maps: list[Map2D],
    *,
    ncols: int = 2,
    log: bool = True,
    min_counts: int = 1,
    percentiles: tuple[float, float] | None = None,
    share_norm: bool = True,
    titles: list[str] | None = None,
    hspace: float = 0.02,
    wspace: float = 0.05,
    h_pad: float = 0.02,
    w_pad: float = 0.03,
    norm: Normalize | None = None,
    **kw,
):
    """
    Creates a grid of maps

    share_norm forces one color scale across the panel
    """
    nrows = int(np.ceil(len(maps) / ncols))
    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=(4.2 * ncols, 4.0 * nrows),
        squeeze=False,
        sharex=True,
        sharey=True,
        constrained_layout=True,
    )
    flat = axes.ravel()

    if norm is not None and percentiles is not None:
        raise ValueError("pass either norm or percentiles, not both")
    if norm is not None and not share_norm:
        raise ValueError("an external norm is a shared norm, keep share_norm=True")
    if share_norm and norm is None:
        norm = shared_norm(maps, log=log, min_counts=min_counts, percentiles=percentiles)

    for i, m in enumerate(maps):
        im = show_map(
            m,
            flat[i],
            norm=norm if share_norm else None,
            log=log,
            min_counts=min_counts,
            cbar=not share_norm,
            **kw,
        )
        if titles is not None:
            flat[i].set_title(titles[i])

    for ax in flat[: len(maps)]:
        ax.label_outer()

    for ax in flat[len(maps) :]:
        ax.set_visible(False)

    fig.get_layout_engine().set(hspace=hspace, wspace=wspace, h_pad=h_pad, w_pad=w_pad)

    if share_norm and maps:
        fig.colorbar(im, ax=axes, label=f"{maps[0].quantity} [{maps[0].unit}]")
    return fig, axes
