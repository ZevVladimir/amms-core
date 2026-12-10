"""
Star formation rate estimators

Only does the physics definitions displaying this as a map is handled by src/amms/core/analysis/maps.py

Two methods:
    from_young_stars    the Sigma_SFR averaged over the last dt. Uses star particle masses and ages. Simulation just needs to record formation times
    from_gas            the instanteous rate carried by gas cells. Only available for AREPO+SMUGGLE simulations that have gas.

DIFFERENT results from the two methods
"""

from __future__ import annotations

import itertools

import numpy as np

from amms.core.analysis.maps import Map2D, project_lonlat, project_map

__all__ = [
    "SFR_UNIT",
    "SFR_UNIT_SKY",
    "_young",
    "lookback_edges",
    "nstar_sky_map_from_young_stars",
    "sfh",
    "sfr_age_slices",
    "sfr_map_from_gas",
    "sfr_map_from_young_stars",
    "sfr_sky_map_from_young_stars",
]

SFR_UNIT = r"$M_{\odot}yr^{-1}kpc^{-2}$"
SFR_UNIT_SKY = r"$M_{\odot}\rm{yr}^{-1}\rm{deg}^{-2}$"


def _young(age, age_min, dt):
    # consistent definition of age window [age_min, age_min + dt]
    age = np.asarray(age, dtype=float)
    return (age >= age_min) & (age < age_min + dt)


def lookback_edges(t_now: float, dt: float, t_start: float = 0.0) -> np.ndarray:
    """
    Creates absolute-time bin edges
        ends exactly at t_now
        steps back by dt
        the partial bin at t_start is dropped (would read as SFR drop)
    """
    n = int(
        np.floor((t_now - t_start) / dt + 1e-9)
    )  # the 1e-9 means exact multiples keep their first bin
    return t_now - dt * np.arange(n, -1, -1)


def sfr_sky_map_from_young_stars(
    lon: np.ndarray,
    lat: np.ndarray,
    mass: np.ndarray,
    age: np.ndarray,
    *,
    dt: float = 0.1,
    age_min: float = 0.0,
    lon_range: tuple[float, float] = (-180.0, 180.0),
    lat_range: tuple[float, float] = (-90.0, 90.0),
    bins: int | tuple[int, int] = 64,
    axis_labels: tuple[str, str] = ("lon [deg]", "lat [deg]"),
    invert_x: bool = True,
    invert_y: bool = False,
    meta: dict | None = None,
) -> Map2D:
    """
    Calculates the Sigma_SFR from young star particles projected onto a sky frame (RA/Dec, Glaactic l/b, ...)

    Same method as sfr_map_from_young_stars but with lon/lat instead of cartesian pos+axes projection

    To get lon/lat use amms.core.analysis.sky or another frame conversion

    per_area is deg^2 not kpc^2
    """
    age = np.asarray(age, dtype=float)
    young = _young(age, age_min, dt)

    rate = np.asarray(mass, dtype=float)[young] / (dt * 1e9)  # Msun / yr

    return project_lonlat(
        np.asarray(lon, dtype=float)[young],
        np.asarray(lat, dtype=float)[young],
        values=rate,
        lon_range=lon_range,
        lat_range=lat_range,
        bins=bins,
        reduce="sum",
        per_area=True,
        quantity="SFR",
        unit=SFR_UNIT_SKY,
        axis_labels=axis_labels,
        invert_x=invert_x,
        invert_y=invert_y,
        meta={
            **(meta or {}),
            "estimator": "young_stars",
            "dt_gyr": float(dt),
            "age_min_gyr": float(age_min),
            "n_young": int(young.sum()),
        },
    )


def sfr_map_from_young_stars(
    pos: np.ndarray,
    mass: np.ndarray,
    age: np.ndarray,
    *,
    dt: float = 0.1,
    age_min: float = 0.0,
    axes: str = "xy",
    extent: float | tuple[float, float, float, float] = 15.0,
    bins: int | tuple[int, int] = 64,
    meta: dict | None = None,
) -> Map2D:
    """
    Calculates the Sigma_SFR from star particles that are younger than dt

    pos in kpc in the frame desired
    mass in Msun
    age in Gyr
    dt in Gyr

    Result in Msun / yr / kpc^2

    Mass passed is the mass at snapshot time not at formation which due to feedback would be an underestimate of the rate worth checking
    """
    age = np.asarray(age, dtype=float)
    # Keep stars formed marginally past snapshot time which can arise from float round off
    young = _young(age, age_min, dt)

    rate = np.asarray(mass, dtype=float)[young] / (dt * 1e9)  # Msun / yr

    return project_map(
        np.asarray(pos, dtype=float)[young],
        values=rate,
        axes=axes,
        extent=extent,
        bins=bins,
        reduce="sum",
        per_area=True,
        quantity="SFR",
        unit=SFR_UNIT,
        meta={
            **(meta or {}),
            "estimator": "young_stars",
            "dt_gyr": float(dt),
            "age_min_gyr": float(age_min),
            "n_young": int(young.sum()),
        },
    )


def nstar_sky_map_from_young_stars(lon, lat, mass, age, *, dt, age_min=0.0, meta=None, **kw):
    """
    Maps the number density of stars per deg^2 with age in [age_min, age_min+dt]
    Same age selection and exact pixel solid angle as used in sfr_sky_map_from_young_stars()
    Mass only is included in the arguments (and not used) so that sfr_age_slices can call estimators in the same way
    """
    young = _young(age, age_min, dt)
    return project_lonlat(
        lon[young],
        lat[young],
        values=None,
        reduce="sum",
        per_area=True,
        quantity=r"$N_\star$",
        unit=r"deg$^{-2}$",
        meta={
            **(meta or {}),
            "estimator": "count",
            "dt_gyr": float(dt),
            "age_min_gyr": float(age_min),
            "n_young": int(young.sum()),
        },
        **kw,
    )


def sfr_map_from_gas(
    pos: np.ndarray,
    sfr: np.ndarray,
    *,
    axes: str = "xy",
    extent: float | tuple[float, float, float, float] = 15.0,
    bins: int | tuple[int, int] = 64,
    meta: dict | None = None,
) -> Map2D:
    """
    The Sigma_SFR from the per-cell instantaneous rate (AREPO StarFormationRate)

    Assumes sfr is Msun/yr per cell need to check against the run's specific unit system
    """
    return project_map(
        pos,
        values=sfr,
        axes=axes,
        extent=extent,
        bins=bins,
        reduce="sum",
        per_area=True,
        quantity="SFR",
        unit=SFR_UNIT,
        meta={**(meta or {}), "estimator": "gas_instantaneous"},
    )


def sfh(
    age: np.ndarray,
    mass: np.ndarray,
    *,
    bins: int | np.ndarray = 20,
    range: tuple[float, float] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Star formation history: (bin edges in Gyr, Msun/yr in each bin)

    Same physics as the map but with one less dimension
    """
    age = np.asarray(age, dtype=float)
    mass = np.asarray(mass, dtype=float)
    total, edges = np.histogram(
        age,
        bins=bins,
        range=range,
        weights=mass,
    )

    return edges, total / (np.diff(edges) * 1e9)


def sfr_age_slices(estimator, *coords, mass, age, edges_gyr, **map_kw) -> list[Map2D]:
    """
    One Sigma_SFR map per age bin [edges[i], edges[i+1]]
    estimator: sfr_map_from_young_stars (coords = pos) or sfr_sky_map_from_young_stars (coords = lon, lat)
    """
    edges = np.asarray(edges_gyr, dtype=float)
    return [
        estimator(*coords, mass, age, dt=hi - lo, age_min=lo, **map_kw)
        for lo, hi in itertools.pairwise(edges)
    ]
