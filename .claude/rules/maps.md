---
paths:
  - "src/amms/core/analysis/maps.py"
  - "src/amms/core/analysis/frames.py"
  - "src/amms/core/plotting/maps.py"
  - "src/amms/core/products.py"
  - "src/amms/core/analysis/sky.py"
  - "src/amms/core/analysis/sfr.py"
  - "src/amms/core/datasets/patel2020.py"
---

# Analysis/plotting layer (built 2026-09-04)

- `analysis/` and `plotting/` import **only numpy + matplotlib** — amms-core is
  installed into `~/.venvs/legacy-gadget` with `pip install -e <repo> --no-deps`.
  Snapshot loading stays in project-repo drivers (`io/` frozen). Pinned by
  `test_analysis_does_not_import_h5py`; h5py is lazy inside `products.py`. (2026-11-06:
  legacy-gadget has h5py via pygadgetreader, so laziness guards nothing today — kept as
  cheap insurance.)
- **`Map2D` is the compute/plot seam.** Batch script writes the product; notebooks and
  plot scripts load and render, never read snapshots. Carries `counts` beside `values`
  so shot noise stays visible; `meta` records the `Frame`. Pending: `save/load` still
  use `np.savez` — delegate to `products.write_product/read_product` (kind `sfrmap`).
- **`histogram2d` returns `[nx, ny]`, `imshow` wants `[ny, nx]`.** `project_map`
  transposes once, at construction. A transposed near-axisymmetric disk looks plausible
  (silent). Pin: one particle at `(5,0,0)`, `extent=10`, `bins=4` → `values[2, 3]`.
- **Face-on rotation = named steps (decided + built 2026-11-19):** `face_on_steps` →
  `RotStep`s Rz(-φ), Ry(-θ), Rz(-α) (φ = atan2(zy,zx), θ = arccos zz, α = in-plane angle
  of the tilted `reference`); `face_on_basis = compose(steps)`. Exact rewrite of the old
  Gram–Schmidt (kept as `face_on_basis_gram_schmidt`, cross-checked in `test_frames.py`
  with golden pins). `Frame` carries `rot_steps` (each with `purpose`, degrees) +
  `pa_convention`; `__post_init__` refuses steps that don't compose to `rotation`;
  frames built from a bare matrix have `rot_steps=()` and stay that way. `from_tracers`
  refuses a non-default `reference` without a named `pa_convention`.
- `reference` default is projected simulation x-axis (`sim_x`). Do not change it to `-z`:
  degenerates when the disk normal nears box z — how isolated AMMS ICs are built. B12
  passes `(0,0,-1)` = `line_of_nodes_clouds_demo` (`y'` = line of nodes).
- **ref = -z ⇒ α ≡ 0 for every zhat** (Rz leaves -z alone, Ry keeps it in x-z): the
  clouds_demo frame *is* the magclouds two-step `align_galaxy_xy` frame. The two-step
  form's flaw (x' jumps 90° near face-on vs box z) is why `sim_x` stays the default.
- Conventions differ by **130.41°** for the current B12 M2 LMC 069 frame (pinned). The
  older 130.65° was measured on an earlier frame (different centre/axis), not a bug.
- Bar split (Massana+2022 N/S comparison): `frame.rotated_z(alpha, purpose=,
  pa_convention="bar_m2_arm_north")`, α = φ₂ (`analysis/fourier.py`) + π·flip, flip by
  eye so the spiral arm is at y' > 0. Choice recorded in `b12.LMC_BAR_SPLIT`; chosen in
  the notebook on `diskstars_*` + `newstars_*` (same frame — assert meta equality).
- Bar diagnostic figures (user adopted 2026-11-22): `products_root()/<dataset_id>/figures/
  <diag>_<galaxy>-<snap>.png`, e.g. `ext_b12-model2/figures/bar-mu-phi_lmc-069.png`, via
  `provenance.savefig` with frame + annulus in `extra`. Notebook diagnostic only — the
  pipeline (`fourier_phase`) is unbinned.
- `fourier_phase` amplitude is |C_m|/C_0 (N-body particle convention) = **half** the A in
  Σ₀[1 + A cos m(φ−φ_m)]. Check the convention before comparing A₂ with a paper.

## Sky chain (verified 2026-12-02, astropy 8.0.3 in a scratch venv — laptop venv has none)

- **B12 box / Patel+2020 axes = astropy `Galactocentric`**: +x Sun→GC (Sun at x = −R0),
  +y along solar rotation, +z NGP (Patel quotes Kallivayalil's definition verbatim). Sign
  controls: flipping y or z sends the LMC/SMC >20° off; **flipping x moves the LMC only ~2°**
  (its x ≈ −1), so the SMC is what pins x (x-flip → 58°, −50°). The `sky.py` docstring's
  "x toward Sun's projection" is wrong; the code is fine. B12 has no MW particles → MW_CENTER = 0.
- **Patel+2020 solar params:** paper states only V_c(8.29 kpc) ≈ 239 + Schönrich (11.1, 12.24,
  7.25); **R0 = 8.29, z_sun = 0** reproduces LMC Table 2 from Table 1 (78.76, −69.19, DM 18.50)
  to 0.01 kpc (inferred, not stated). Its SMC row is ~1 kpc off its own Table 1 under any R0 —
  unexplained, don't chase.
- **`patel2020.LMC_CENTER` z = −26.83 is a typo; Table 2 (arXiv v2) and the recomputation give
  −27.83.** Typo shifts the sky LMC 0.95° (→ 81.44, −69.38) and the anchor 5.27 → 4.65 kpc.
  Confirm against the ApJ PDF once.
- B12 M2 069 LMC centre, unanchored, default astropy → (64.3°, −69.2°, 48.8 kpc): **5.8° west of
  the real LMC.** SMC → (35.3°, −69.1°, 54.4) — 8° off.
- **Lon/lat pixel solid angle = Δlon·(sin δ_hi − sin δ_lo)**, not Δlon·Δδ (overstates area by
  1/cos δ: 2.89× at δ = −69.75). cos-midpoint form agrees to 3e-6 at 0.5° pixels; use the exact form.
  `sfr_maps_b12` window (40–80, −77…−60, 0.5°) → 29×34, flat pixel 0.690 deg², true 0.229–0.496.
- **Double-division bug fixed in b4b2d7c** (`_reduce2d(per_area=False)` + solid-angle divide in
  `project_lonlat`). Pinned by `tests/test_maps.py` with **non-1° pixels** — at 1°×1° a leftover
  flat divide is ×1 and invisible. Every radec npz/figure before b4b2d7c (incl. the 2026-11-12
  `b12_analysis` push) is normalised wrong, no meta marker → regenerate. `Map2D.pixel_area` is
  still flat for lonlat.
- Sky SFR slices are built in the notebook from `newstars` (`Frame.from_dict(meta["frame"]).to_box`
  → RA/Dec → `sfr_age_slices`), not cached; figures `ext_b12-model{N}/figures/
  sfr-radec-slices_{galaxy}-069.png` (user-approved 2026-12-02). Mazzi+2021 age edges.
  `tests/test_sky.py` skips on the laptop (sky.py imports astropy at module top).
- LMC at 50.12 kpc: 1° = 0.875 kpc, 1 deg² = 0.765 kpc² (plane ⊥ LOS; projected, not face-on).
