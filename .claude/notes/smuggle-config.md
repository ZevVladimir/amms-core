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
- usedvalues lacks 4 required params + `WindSpeedFactor`. **All 5 are in
  `from_laura/param_for_isolated_setup.txt:186-190` (grepped 2026-12-16):**
  `WindSpeedFactor 1`, `ThermalFeedbackEfficiency 1`, `FeedbackWeightingPow1 1`,
  `FeedbackWeightingPow2 0`, `FeedbackWeightingType 6` (omega / rho^Pow1, inverse-density
  bias — **not** type 4, the earlier guess was wrong). **Decided 2026-12-16 (user): use
  Laura's values; not asking Ethan.** Basis: Ethan said the feedback model is set in the
  param file and Laura's Config is standard SMUGGLE. Accepted gap: his own usedvalues
  doesn't list these 4, so equivalence to his run is unverified.
- **Unknown param tags are fatal** ("Tag not allowed", `arepo-smuggle:src/io/parameters.cc:160-167`)
  unless Config has `ALLOWEXTRAPARAMS`. Ethan's `NumFilesWrittenInParallel` is not registered in
  our checkout → renamed `MaxFilesWithConcurrentIO` (Laura's "added at run time" block has it).
- Param docs coverage of Ethan's 108 (2026-12-17): 80 in `documentation/core_param_options.md`
  (softening as `SofteningComovingType%d`), 14 in `modules_gfm.md`, 14 undocumented → source:
  SMUGGLE block `module_smuggle.cc:42-91`; `MeanVolume` `parameters.cc:904`,
  `GasMetallicityInSolar` `parameters.cc:1794`.
- `OB_MassTransferOn` implies `SMUGGLE_AGB_WINDS`, which here also needs `WindSpeedFactor`.
- Differs from run #1 beyond SMUGGLE: softening 0.016 vs 0.07, MaxSizeTimestep 0.0002 vs
  0.005, CourantFac 0.4 vs 0.3, ErrTolIntAccuracy 0.025 vs 0.012, TopNodeFactor 5 vs 2.5,
  ActivePartFrac 0.05 vs 0.01, MinimumDensityOnStartUp 5e-10 vs 1e-10, snapshots 5 Myr.
- **HubbleParam 0.7 vs our 1** with h=1 ICs. Gravity ignores h; SMUGGLE converts code →
  cgs with h (density ×h², e.g. `arepo-smuggle:src/modules/smuggle/stellar_feedback_util.cc:73`,
  SN energy/ejecta mass ×h `smuggle_stellar_evolution_util.cc:69-71`) → with h=1 ICs, 0.7
  makes gas read 0.49× as dense (DensThreshold effectively ~2× higher) and rescales feedback
  budgets, silently. **Docs are wrong:** `core_param_options.md` says HubbleParam is "Ignored if
  ComovingIntegrationOn=0", but nothing resets it (only `Test_Cooling_Metal` sets 1.0) and
  primordial cooling uses it unconditionally too (`arepo-smuggle:src/cooling/cooling.cc:92,169`)
  → it matters for any run with cooling, incl. SH03 run #1 (user raised the doc, 2026-12-17).
  **Answered by Jahn+23 (2026-12-17): 0.7 is intentional** — Ethan reads
  edw1 code units as /h (facts in `rules/ics.md`). So the real choice for smc_003 is which
  galaxy: h=0.7 (Ethan's, comparable to his paper) vs h=1 (run #1's) — user's call.
  Paper: UVB = Faucher-Giguère+09 (`TREECOOL_fg_dec11`?) but Laura's param uses
  `TREECOOL_old`. **Ethan's usedvalues (2026-12-17): all 4 tables from his own
  `/home/ejahn003/smuggle/tables/`** — `TREECOOL_old`, `Yields`,
  `cooling_metal_UVB_self_shielding_Rahmati12.hdf5`, `SelfShielding_Rahmati12` → ask for the
  whole dir; sha-compare his TREECOOL_old/SelfShielding with `arepo-smuggle:data/` before
  assuming equal. Paper's FG09 citation vs TREECOOL_old: unresolved, minor. Fixed solar Z.
  **Received 2026-12-17** in `.../ethan_dwarf_1e6/ethan_ref_run/tables/` (+ TREECOOL_AGN,
  TREECOOL_fg_dec11, healray_sources.txt). All 5 shared files sha-identical to Puma
  `arepo-smuggle/data/`. `Yields/` = svn checkout (`.svn/`), AGB.hdf5 + AGB_Karakas.hdf5 +
  AGB_Margio.hdf5 + Lifetimes/SNIa/SNII; `tables/sha256.txt` written (Yields + metal cooling).
  **smc_003 machine → Launch (user, 2026-12-17; supersedes Puma)**: Ethan offered SUs; asked
  ~20k on a 3–10× SMUGGLE/SH03 guess (≈1.8k SU per code unit SH03, 1 node). `myproject` still
  0.00 used after all scaling jobs → SU accounting not visible; don't trust balance.
- **smc_003 decided 2026-12-17 (user):** Launch (was Puma, see above); **full reproduction of Jahn+23 fiducial**
  (goal: reproduce his figures) → h=0.7, his values as review starting point,
  `baseline: null` + notes "reproduces Jahn+23 fiducial". **No SH03 reproduction.** smc_001
  unchanged = SH03 h=1 cost/scaling reference; SH03→SMUGGLE cost rung no longer clean
  (h, softening, timesteps all differ) → say so in smc_003 notes. User still reviews every
  param item by item (Obsidian: concept note `Research/Concepts/SMUGGLE.md` + table in
  `Research/AMMS/Decisions/`) → don't propose a full Config.sh/param.txt until asked.
- Ethan's run control: TimeMax **4** code (= 3.91 Gyr/h = 5.6 Gyr physical at h=0.7; paper
  analyses 2 Gyr/h ≈ 2.045 code), TimeBetSnapshot 0.005 (≈7 Myr phys), all softening 0.016,
  TimeLimitCPU 900000.
- Tables: `TREECOOL_old`, `SelfShielding_Rahmati12` ship in `arepo-smuggle:data/`.
  **Not on Puma, not in the repo (checked 2026-12-16):** `YieldTablePath` dir (needs
  `AGB.hdf5 SNIa.hdf5 SNII.hdf5 Lifetimes.hdf5`, `arepo-smuggle:src/GFM/stellar_evolution_vars.h:116-119`)
  and `CoolingTablePath` `cooling_metal_UVB_self_shielding_Rahmati12.hdf5`. Laura's param
  points at her Harvard dir `/n/home15/lsales/work/codes/Arepo_GFM_Tables/{Yields,Cooling}`
  → get from Ethan (blocker for any SMUGGLE start). Laura's `SelfShieldingFile` is empty,
  `OB_MassTransferOn 0`; the 5 feedback params sit under `%--- Added at run time`.
- **Ethan's Config (from_laura, read 2026-12-07):** every flag exists in our checkout and
  Template-Config.sh **except `PERIODIC`** (removed in AREPO2; Makefile checks Config
  against the template, `Makefile:321`) → drop it; hydro is periodic unless `REFLECTIVE_*`.
  Old MPI workarounds (`NO_MPI_IN_PLACE`, `NO_ISEND_IRECV_IN_DOMAIN`,
  `FIX_PATHSCALE_MPI_STATUS_IGNORE_BUG`), `DOUBLEPRECISION_FFTW` (no PMGRID), `DEBUG`:
  candidates to drop. Has refinement split/merge, `NODEREFINE_BACKGROUND_GRID`,
  `TREE_BASED_TIMESTEPS`, `ADAPTIVE_HYDRO_SOFTENING`, `VORONOI_DYNAMIC_UPDATE`; lacks
  `HIERARCHICAL_GRAVITY`, `OVERRIDE_PEANOGRID_WARNING`, `STELLARAGE` (run #1 has them).
  `SMUGGLE_AGB_WINDS` → `WindSpeedFactor` missing from Ethan's usedvalues (Laura's: 1).
  `SMUGGLE_DISCRETE_SN`/`PHOTOIONIZATION_FEEDBACK` params have defaults. Any further
  GFM params our version requires only show at the first smoke start.
- Which params the SMUGGLE reference run uses: user's item-by-item review (see above).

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
