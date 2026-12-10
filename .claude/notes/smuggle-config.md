# Config.sh / param.txt for SH03 and SMUGGLE runs

Read before proposing Config.sh flags or param.txt values. Template for new runs:
`smc_001_edw1_sh03`'s Config.sh / param.txt / env.sh (see `.claude/rules/arepo-output.md`).

## Decision: plain hydro + gravity + SH03 SFR first, SMUGGLE after

Validates param.txt/units/mesh independently of SMUGGLE calibration. Done for `edw1`;
`smct1` needs IC fixes first (see `.claude/rules/ics.md`).

Dry-run flag set (derived from `Template-Config.sh` + docs + IC header):

    NTYPES=6  VORONOI  HAVE_HDF5  DOUBLEPRECISION=1  SELFGRAVITY
    GRAVITY_NOT_PERIODIC  HIERARCHICAL_GRAVITY  REGULARIZE_MESH_CM_DRIFT
    REGULARIZE_MESH_FACE_ANGLE  COOLING  USE_SFR  SOFTEREQS  METALS
    STELLARAGE  NSOFTTYPES=4   (+ OVERRIDE_PEANOGRID_WARNING, needed in practice)

Riemann solver/reconstruction left at defaults. Undecided:
`REFINEMENT_SPLIT_CELLS`/`MERGE_CELLS`, `ADAPTIVE_HYDRO_SOFTENING`, per-type softening
(generator used flat 0.1 kpc).

## Don't copy from `examples/galaxy_merger_star_formation_3d`

~1e6 Msun cells in kpc/h. Under `REFINEMENT_VOLUME_LIMIT`, Volume < 2·`MinVolume`
returns "don't refine" *before* the mass criterion
(`arepo-smuggle:src/refinement/criterion_refinement.cc:133` vs `:266`), so its
`MinVolume 1` silently disables mass refinement for ~600 Msun cells. Same for
`MinimumComovingHydroSoftening 1.0`. Its `HubbleParam 0.6774` is wrong for h=1 ICs.

## SMUGGLE (source-verified; the doc stub is useless)

- Plugin module; authoritative param list is `onRegisterParameters` in
  `arepo-smuggle:src/modules/smuggle/module_smuggle.cc:42-91`, not `parameters.cc`.
- **`SMUGGLE_SFR` requires `USE_SFR`** (`arepo-smuggle:src/modules/smuggle/smuggle_sfr.cc:25`).
  SH03 params (`MaxSfrTimescale`, `FactorSN`, `FactorEVP`, `TempSupernova`,
  `TempClouds`, `FactorForSofterEQS`) live in `parameters.cc`'s `#if !defined(SMUGGLE_SFR)`
  branch (~1962) and **do not apply** under SMUGGLE.
- `SMUGGLE_RADIATION_FEEDBACK` needs `SMUGGLE_STAR_FEEDBACK` + `GFM_STELLAR_EVOLUTION`
  (`arepo-smuggle:src/io/parameters.cc:3386`); `onCheckModuleDependencies` is a no-op
  (`module_smuggle.cc:40`), so thermal-only `SMUGGLE_STAR_FEEDBACK` doesn't need GFM.
- `METALS` requires `USE_SFR`.
- **Minimal set:** `SMUGGLE USE_SFR SMUGGLE_SFR SMUGGLE_STAR_FEEDBACK` + dry-run flags.

## Ethan's fiducial SMUGGLE run (same IC lineage as edw1) — received 2026-12-07

`/groups/gbesla/zvladimir/ics/ethan_dwarf_1e6/ethan_ref_run/`: `parameters-usedvalues-
fiducial-smuggle` + `from_laura/{Config,param}_for_isolated_setup.txt` (Config not yet
read). `ReferenceGasPartMass 5.96514e-08` = edw1 gas/1e6. Older code version:
- Lacks 4 required params. **Cost-test values (inferred, user asking Ethan):**
  `ThermalFeedbackEfficiency 1` (no boost, `stellar_feedback_util.cc:131`),
  `FeedbackWeightingType 4` (omega, Marinacci+19), `Pow1/Pow2 0` (dead for type 4).
- `OB_MassTransferOn` implies `SMUGGLE_AGB_WINDS`, which here also needs `WindSpeedFactor`.
- Differs from run #1 beyond SMUGGLE: softening 0.016 vs 0.07, MaxSizeTimestep 0.0002 vs
  0.005, CourantFac 0.4 vs 0.3, ErrTolIntAccuracy 0.025 vs 0.012, TopNodeFactor 5 vs 2.5,
  ActivePartFrac 0.05 vs 0.01, MinimumDensityOnStartUp 5e-10 vs 1e-10, snapshots 5 Myr.
- **HubbleParam 0.7 vs our 1** with h=1 ICs — flagged to user (threshold conversions).
- Tables: `TREECOOL_old`, `SelfShielding_Rahmati12` ship in `arepo-smuggle:data/`;
  `Yields/` + `cooling_metal_UVB_self_shielding_Rahmati12.hdf5` from Ethan.
- **Ethan's Config (from_laura, read 2026-12-07):** every flag exists in our checkout and
  Template-Config.sh **except `PERIODIC`** (removed in AREPO2; Makefile checks Config
  against the template, `Makefile:321`) → drop it; hydro is periodic unless `REFLECTIVE_*`.
  Old MPI workarounds (`NO_MPI_IN_PLACE`, `NO_ISEND_IRECV_IN_DOMAIN`,
  `FIX_PATHSCALE_MPI_STATUS_IGNORE_BUG`), `DOUBLEPRECISION_FFTW` (no PMGRID), `DEBUG`:
  candidates to drop. Has refinement split/merge, `NODEREFINE_BACKGROUND_GRID`,
  `TREE_BASED_TIMESTEPS`, `ADAPTIVE_HYDRO_SOFTENING`, `VORONOI_DYNAMIC_UPDATE`; lacks
  `HIERARCHICAL_GRAVITY`, `OVERRIDE_PEANOGRID_WARNING`, `STELLARAGE` (run #1 has them).
  `SMUGGLE_AGB_WINDS` → **`WindSpeedFactor` also missing** (5th param for Ethan).
  `SMUGGLE_DISCRETE_SN`/`PHOTOIONIZATION_FEEDBACK` params have defaults. Any further
  GFM params our version requires only show at the first smoke start.
- Which params the SMUGGLE reference run uses (Ethan's full set vs run #1 gravity/timestep):
  on hold, user's call.

## Open blocker — physical, not mechanical

8 params registered with **no default** (`module_smuggle.cc:53-67`), deliberately (optional
ones use `add_param_*_with_default`): `CritOverDensity`, `DensThreshold`,
`SfrEfficiency`, `FeedbackEfficiency`, `ThermalFeedbackEfficiency`,
`FeedbackWeightingPow1`, `FeedbackWeightingPow2`, `FeedbackWeightingType`.
**Do not invent values** — wrong calibration fails silently as wrong physics. Source:
Marinacci+2019 (arXiv:1905.08806) or Federico Marinacci.
`FeedbackWeightingType` switch (`arepo-smuggle:src/modules/smuggle/stellar_feedback_util.cc:319-364`):
0 top-hat/volume, 1 top-hat/mass, 2 kernel volume, 3 kernel mass, 4 omega, 5
density+distance (Pow1, Pow2), 6 omega inverse-density (Pow1), 7 as 6 with pivot at
`10*DensThreshold` (Pow1). Pow1/Pow2 are dead unless type is 5/6/7.
