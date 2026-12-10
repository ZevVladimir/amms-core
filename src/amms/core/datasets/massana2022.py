"""
Massana et al 2022, MNRAS 513, L40 (2022MNRAS.513L..40M): SMC global SFH, Fig. 2 top panel

Table supplied by Massana in email to Gurtina. Not published.
    Details in src/amms/core/datasets/data/massana2022/SOURCE.md
"Global" = 68 of 74 SMASH Voronoi bins
Central (crowded) and shallow bins are excluded (Sec 4.1)

File unit is 1e-9 Msun/yr/pc^2
"""

from __future__ import annotations

from importlib.resources import files

import numpy as np

from amms.core.datasets.obs import ObsSFH, contiguous_edges

DATA = files("amms.core.datasets") / "data" / "massana2022"
SFH_FILE = "Massana22_Fig2_SFR_table_completeness25.txt"
FILE_UNIT_TO_MSUN_YR_KPC2 = 1e-9 * 1e6  # 1e-9 Msun/yr/pc^2 -> Msun/yr/kpc^2


def sfh_path():
    return DATA / SFH_FILE


def load_sfh() -> ObsSFH:
    # Column order in the fileA: age_min age_max mean_SFR high_SFR low_SFR
    age_min, age_max, mean, high, low = np.loadtxt(sfh_path(), unpack=True)
    if not np.all((low <= mean) & (mean <= high)):
        raise ValueError("expected low <= mean <= high in every row; column order changed?")
    f = FILE_UNIT_TO_MSUN_YR_KPC2
    return ObsSFH(
        lookback_edges_gyr=contiguous_edges(age_min, age_max),
        sigma_sfr_msun_yr_kpc2=mean * f,
        lo_msun_yr_kpc2=low * f,
        hi_msun_yr_kpc2=high * f,
        source="Massana+2022 Fig. 2",
        region="SMC global: 68/74 SMASH Voronoi bins, 6 central bins excluded",
        meta={
            "file": SFH_FILE,
            "file_unit": "1e-9 Msun/yr/pc^2",
            "band": "Hidalgo+2011 / Rusakov+2021 uncertainties",
            "completeness": "50% at M_I = 2.5 (inferred from filename 'complteness25')",
        },
    )
