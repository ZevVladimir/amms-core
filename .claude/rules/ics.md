---
paths:
  - "src/amms/core/ics.py"
  - "src/amms/core/codes/makegalaxy.py"
  - "src/amms/core/tools/ic_sanity.py"
  - "tests/test_ic*.py"
  - "tests/test_makegalaxy.py"
---

# ICs — generation routes and known files

Read before touching IC checks, or proposing IC regeneration / grid steps.

## Validated (Puma 2026-11-04)

`ics.py` + `codes/makegalaxy.py` + `amms ic-sanity`: stage-1 dwarf, gridded dwarf and
smc_test pass mass/count/hash. Ethan's double-shifted file FAILs `mass_type0` at
16.25%; its sha256 `3909e986…` confirms the top-level `dbl_shift_*` rename was the
broken file. `.parameters` is `%g` (6 sig. digits, ~5e-6 rel) → `MASS_RTOL = 1e-5`.

## Registered files

- `edw1` = gridded Ethan dwarf (`efcaf95e…`). Stage-1 `ics_dwarf_live_1e6.hdf5`
  sha256 `617facab35305df8b516dfbc26b50b632a44278f2c35ad4fe7d8a31b7a327f47` —
  **reuse it, never regenerate just to fix the grid** (grid step ~2 min).
- edw1 input (`dwarf_input_live_1e6.txt`): N_HALO 30M, N_DISK 2e5, N_GAS 1e6, N_BULGE 2e4,
  `H 0.7` = **disk scale length** (kpc), not Hubble; MakeGalaxy hardcodes `HUBBLE 1.0`
  (`makegalaxy:globvars.h:35`, written to header HubbleParam) → code-unit M200 ≈ 1.59;
  particle masses halo ~507 / gas ~597 / disk ~560 / bulge ~398 (×1e10/1e10 code) —
  **equal-mass by design** (anti spurious heating, Ludlow+19 caveat in Jahn+23 §3.1.1;
  N_DM = 30 N_gas there); don't lower N_HALO for cost.
  **Ethan treats code units as h-scaled, h = 0.7** (Jahn+23 MNRAS 520 461, Table 1: run
  `HubbleParam 0.7`; m_bary ≈ 850 = 597/0.7, m_DM ≈ 723 = 507/0.7 — paper prints "7200",
  typo; M200 2.17e10 ≈ 1.59/0.7; but softening quoted 16 pc = 0.016 code, not /h). Run #1
  used HubbleParam 1 → physical Msun = code → **run #1 is a 0.7×-mass/length/time version
  of Ethan's galaxy**, and the Msun figures above are code×1e10 under h=1. `codes/arepo.py`
  `Units` divides by `hubble`, so analysis follows whatever the run used. **Header confirmed
  2026-12-07** (gridded file): NumPart_Total [2374442, 30000000, 200000, 20000, 0, 0];
  MassTable [0, 5.0679e-8, 5.5967e-8, 3.9800e-8] → types 1-3 have no `Masses` dataset.
- **`edwnb1` (planned, 2026-12-07)** = DM+stars cost control: edw1 input with
  `MD 0.0070310` (=0.0445×0.158, keeps stellar disk mass), `GasFraction 0`, `N_GAS 0`,
  new OutputFile; all else same. Halo +3.9% (absorbs gas mass, `makegalaxy:structure.c:88-90`),
  new random draws, no grid step. **Registered 2026-12-17**:
  `/groups/gbesla/zvladimir/ics/ethan_dwarf_nbody/ics_dwarf_nbody.hdf5`, sha256 `585b6343d6d4…`;
  MassTable [0, 5.26676e-8, 5.59674e-8, 3.98005e-8]; ic-sanity all PASS; MakeGalaxy_new
  sha256 `d657f162…` = edw1's binary; ~18 h wall; `ic-plots` ran (gas-free OK).
- **`edwlr1` (in progress, 2026-12-14)** = edw1 ×0.1 N every component,
  `/groups/gbesla/zvladimir/ics/ethan_dwarf_1e5/`. Input diff vs edw1 = N_* + OutputDir/File
  only (verified). Stage-1 `ics_dwarf_live_1e5.hdf5` sha256 `77174c4236ee41ac…` (in
  `sha256.txt`), ic-sanity all PASS (gas 0.0596514 = edw1, so run ReferenceGasPartMass
  5.96514e-07). Grid step 2026-12-14 (24 tasks): `-with-grid` sha256 `451f899b34ed…`,
  NumPart_Total [240341, 3e6, 2e4, 2e3] (gas cells ≈ 0.101× edw1's → really 10× lower,
  background adds ~140k), gas mass 0.0596514 before = after remap, disk median
  (100.01, 100.01, 100.00) → single shift; grid log suggests ReferenceGasPartMass 5.96514e-07
  (= run value). ic-sanity `--gridded` PASS. Dir holds `build_commit.txt`,
  `build_patch.diff`, `arepo_grid_sha256.txt`, `arepoconfig_used.h`; failed 31-task log in
  `failed/`. Tag registration pending.
- **`hrsmc1`** (registered 2026-12-16) = Himansh's gas-free Gadget-4 SMC IC,
  `/groups/gbesla/zvladimir/ics/rathore_lmcsmcmw36/ics_smc.hdf5`, sha256 `c0aab800…0f27`;
  ic-sanity upstream_hash PASS, no budget check (only MakeGalaxy *input* params on hand).
  Header + context: `.claude/notes/rathore-repro.md`. Same N per type and halo mass as
  smct1 but a **different realization** (coords differ, checked 2026-12-16).
- `smct1` = `/groups/gbesla/zvladimir/ics/smc_test/ics_smc.hdf5`, sha256
  `ba288d154e51774b106e296d44504eae7da263b6e84339cf5fdd4ab701930a6b`.
  `NumPart_Total=[522000 gas, 500000 dm, 1044000 disk, 0, 0, 1 BH]`, `HubbleParam=1`,
  `BoxSize=0` (ignored; gas still must be shifted into the box), no bulge. PartType0/2
  carry `Metallicity`; PartType2 carries `StellarFormationTime`
  (`DiskPopMode=exponential`). float32 → no `INPUT_IN_DOUBLEPRECISION`. Units kpc /
  1e10 Msun / km/s, inferred from the mass budget (halo 1.796 vs `M200=1.84741`), not
  from an explicit generator note.

## Two routes, both MakeNewDisk (Springel+05 Hernquist halo + exp disk), different binaries

- **Ethan's dwarf:** `MakeGalaxy_new` (Himansh, `/groups/ejahn/.../MyMakeGalaxy`); the
  `makegalaxy` checkout matches it (assert string `ZSIZE-1`). Stage 2:
  `arepo_grid/Arepo_grid` (`ADDBACKGROUNDGRID=32`, `SHIFT_BY_HALF_BOX`, BoxSize 200).
- **smc_test:** `MakeGalaxy_puma9_modified_bulge` (Himansh,
  `/home/u19/himansh/makegalaxy_puma9`). **Source not on disk** (hardcodes ZSIZE=512),
  no generator log — provenance gap.
- `bin_hdf_conv.py` produced neither (both wrote HDF5 directly). The garbled-name dwarf
  duplicate is byte-identical (`makegalaxy:main.c` unterminated `strncpy`, harmless).

## Box / grid facts

- **AREPO terminates if any gas cell is outside `[0, BoxSize]` under
  `GRAVITY_NOT_PERIODIC`** (`arepo-smuggle:src/main/init.cc:2642-2657`). Origin-centred
  gas needs a shift and probably a background grid.
- **The gridded dwarf from Ethan was shifted twice** (+100 `SHIFT_BY_HALF_BOX` in
  `arepo-grid:src/init.c`, +100 by the grid's own shift) → galaxy at (200,200,200), gas
  5.97e8 → 9.69e7 Msun (84% lost), Metallicity/StellarFormationTime dropped. New cells
  only for empty leaves inside (0,BoxSize)^3
  (`arepo-grid:src/add_backgroundgrid/add_bggrid.c:87-89`); an old particle with no new
  cell in its Hsml deposits nothing, silently. Second shift fires because `xmin<0` for
  *any* particle (`arepo-grid:src/add_backgroundgrid/add_bggrid.c:421`). Same logic in
  arepo-smuggle (`arepo-smuggle:src/main/init.cc:2620`,
  `arepo-smuggle:src/add_backgroundgrid/add_bggrid.cc:420,471`). `SHIFT_BY_HALF_BOX` runs
  in `init()`, i.e. every start except restart files
  (`arepo-smuggle:src/main/main.cc:452`) — re-shifts on restart-from-snapshot.
- **Can't just drop `SHIFT_BY_HALF_BOX`:** the gas-in-box check follows it
  (`arepo-grid:src/init.c:2968-2984`), before the grid's auto-shift (tried 2026-10-16).
  Fix used: keep it in the grid build, patch `add_bggrid.c:421` to test `xmin_gas_glob`.
  Production build must not set it (IC already in box coords).
- **Collisionless particles outside the box are safe** (audited 2026-10-16): grid run
  builds domain from gas + box, gravity tree from gas; halo/stars written back
  unchanged. `do_box_wrapping` skips non-gas under GRAVITY_NOT_PERIODIC. Real limit: the
  *gas* mesh is periodic even with non-periodic gravity — keep outflows inside BoxSize.
  Diff the logged gas mass before/after remap; the printed `ReferenceGasPartMass`
  inherits any loss.
- Grid-step Puma constraints: NTask <= `min_topleave_num` = (len_gas·GridSize/BoxSize)³
  (`arepo-grid:src/add_backgroundgrid/add_bggrid.c:445-472`; GridSize never doubles when
  BoxSize/len_gas < GridSize param 20) → depends on the sampled gas extent: edw1 61,
  edwlr1 **28** (31 tasks failed 2026-12-14; fewer gas particles → smaller extent);
  `MaxMemSize` must fit memory/task (9000 with `cpus-per-task=2` worked). Output lands
  at `<InitCondFile>-with-grid`, beside the input (`arepo-grid:src/io.c:796`).

- **Grid-step param values that are inert** (verified 2026-12-11, laptop arepo_grid = same
  lines): `init()` returns at `add_backgroundgrid()` (`arepo-grid:src/init.c:1351`) before
  `MinimumDensityOnStartUp` (`init.c:1554`) is applied; `ReferenceGasPartMass` only sets
  TargetGasMass/prints (`init.c:366-378`). So edw1's grid param (6.3345e-07, 5e-10,
  MeanVolume, HubbleParam 0.7) didn't shape the IC; run values live in the run param
  (run #1: ReferenceGasPartMass 5.96514e-08, MinDens 1e-10, softening 0.07 all types,
  GasSoftFactor 2.5). Grid log prints "Suggested value for ReferenceGasPartMass" = gas mass
  after remap / old gas count (`add_bggrid.c:290-292`) → cross-check for the run param.
- **edw1 provenance gap:** `build_commit.txt` = f18a5b80 but the gas-only shift patch is
  **uncommitted** in Puma `~/codes/arepo-grid` (branch `grid-noshift`; `git diff --stat`:
  `add_bggrid.c` +5/-1, `systypes.make` 8/8) → the commit alone doesn't reproduce edw1;
  only the hand note in `sha256.txt` says "patch". New ICs: save `git diff` + binary sha256.
- **`run_grid.sh` hardcodes `--chdir=.../ethan_dwarf_1e6`** + writes build_commit/arepoconfig
  there → a copied script run unchanged would overwrite edw1's registered `-with-grid`
  (output = `<InitCondFile>-with-grid`). New scripts: no `--chdir`, sbatch from the IC dir.
- edw1 `run_make_dwarf.sh`: `--account=ejahn`, 72 h, log to `./output_dwarf/` (must exist
  before sbatch), `module load gsl hdf5` only.
- **MakeGalaxy output naming** (`makegalaxy:main.c:120-139`): appends `.hdf5` if absent →
  `OutputFile x.dat` writes `x.dat.hdf5` and the `.vc` name comes from an unterminated
  `strncpy` (garbled/empty). `OutputFile x.hdf5` → clean `x.hdf5` + `x.vc` (cwd). Use that.
- Background grid cell count is not set by N_GAS (edw1: 1e6 gas → 2,374,442 cells; run #1
  end 1.94M) → a 10× lower N_GAS IC may have ≫1e5 cells; read the grid log counts.

## Generator facts

- **MakeGalaxy's 41 h is ~40 h in velocity sampling.** `set_halo_velocities`
  (`makegalaxy:haloset.c:154-162`, same `makegalaxy:bulgeset.c:118-126`) recomputes
  `comp_phi` on every rejection at a fixed position; hoisting it is exact (`srand48(666)`,
  no global writes). Makefile also has `OPTIMIZE = -g` (-O0).
  **Speedup plan (user, 2026-12-17):** exact first (hoist + `-O2`, h5diff vs old binary and
  vs edwlr1 stage-1), measure, then decide on non-exact routes (OpenMP + per-particle RNG,
  phi-table interp). Overnight is enough for now. Phase 1 = gprof on edw1 input with N ÷100.
  Binary/branch names undecided. Plan: `~/.claude/plans/i-want-to-look-serialized-cosmos.md`.
- smc_test `FactorForSofterEQS=1`: vertical structure solved with SH03 eff. EOS
  (`makegalaxy:effmodel.c:166`) but `u` written flat 1e4 K and SMUGGLE has no eff. EOS →
  expect vertical collapse at t=0. Dwarf used 0, consistent. `U4MOD` off.
- **`.vc` file** (`makegalaxy:main.c:129-149`): written to the **cwd**, not OutputDir
  (OutputDir join commented out), as `<OutputFile minus .hdf5>.vc`. Layout: param header
  ending `done` (`main.c:217`); `POINTS`=1000; R grid (R200/1000 · i); then **v_c² (not
  v_c)** for total, disk, halo, bulge (`makegalaxy:toomre.c:97+`); then Toomre count + R
  (≤ 6H) + Q stars + Q gas (`toomre.c:42`, GB gas-modified; Makefile builds `toomre.o`,
  not `toomre_orig`). Laptop has only the example `ics_mw.vc`. Puma: `smct1` →
  `/groups/gbesla/zvladimir/ics/smc_test/ics_smc.vc`. edw1 candidate is a file named
  just `.vc` in the old MakeGalaxy run dir (now
  `/groups/gbesla/zvladimir/ics/ethan_dwarf_1e6/ics_dwarf_live_1e6.vc`, copied 2026-11-18
  with the tables, `MakeGalaxy_new`, input and job log; old dir renamed
  `make_ics_from_ethan/MakeGalaxy.TO_DELETE`) — the garbled OutputFile
  fails `strstr(".hdf5")`, so buf stays empty. **Verified 2026-11-17:** header identical
  to `output_dwarf/ics_dwarf_live_1e6.hdf5.parameters` (diff = only the `done` line the
  check stripped); mtime 2026-09-11 08:09:30.63, same second as the garbled-name
  `.parameters` → written by that run. Proper-name rerun at 15:11 left no `.vc` under
  `/groups/gbesla/zvladimir/ics` (ran from another cwd?). Use `.vc` for edw1; it models
  the stage-1 IC (pre-grid).
- **`.vc` exact layout** (`makegalaxy:toomre.c:42-140`): header = `write_header` =
  `.parameters` (so `read_parameters` reads it); `1000`; R (`%f`, R200/1000·i); v_c²
  total, disk (tree), halo, bulge (`%f`, (km/s)²); blank; count; `list_R` (log grid,
  `init.c:173`, ≤ 6H); Q stars; Q gas (`%g`). Header fields are *ratios* for `z0`
  (DiskHeight; Z0 = z0·Rd, `structure.c:145`) and `BSize`; `a` is the bulge scale A itself;
  `Rd` = H. No `PowerLawGamma` in header → GasD=2 gas profile not reconstructible.
- **smct1 `.vc` (Himansh's MakeGalaxy_puma9) adds marker lines** `starting list R`,
  `ending list R`, `starting Q`, `ending Q`, `starting Qg`, `ending Qg` (lines 5041-6221,
  6221 lines; `done` at 36). `read_vc` must drop lines starting
  `starting`/`ending`. Count line `390` precedes `starting list R` (verified 2026-11-18);
  `ic-plots` parsed it.
- **ic-plots first results (2026-11-18).** edw1: Σ, ρ, sech² median |z| and stellar Q all
  match the `.vc` model → `profiles.py` + frame validated. smct1: measured stellar Q is
  **~1.9× below** `.vc` Q_stars at every R (min ~3 vs ~6); its disk-tree v_max 26.3 km/s
  matches Freeman with stars+gas (28.0), not stars only (19.8) → puma9's tree includes
  gas, unlike `makegalaxy:force.c:452`. Source missing → can't say which Q it computed;
  trust the measured Q (it is what AREPO sees). smct1 f = 0.5, GasD 0 → gas Σ = stellar Σ.
- edw1 registered path is `/groups/gbesla/zvladimir/ics/ethan_dwarf_1e6/`, **not**
  `MakeGalaxy/output_dwarf/`; run #1 `InitCondFile` is run-dir relative. Moving the
  MakeGalaxy dir breaks no registered path. **Name collision:**
  `MakeGalaxy/output_dwarf/ics_dwarf_live_1e6-with-grid.hdf5` is the broken double-shifted
  `3909e986…`, same filename as edw1 — never copy it into `ethan_dwarf_1e6/`. Stage-1 in
  `output_dwarf/` is `617facab…`.
- **.vc Q_gas is not the IC's Q:** `toomre.c:73` uses c_s² = γ·U4·(ρ/ρ_th)^-½ (SH03 eff.
  EOS); IC gas is u = U4 flat (`gasset.c:87`), c_s² = γ(γ-1)u. Q_* (`toomre.c:65`) uses
  stellar-only M_DISK (`structure.c:89`) — comparable.
- Analytic profiles: halo ρ = M_HALO/(2π)·RH/(r(r+RH)³) (`halo.c:204`, RH = R200/CC,
  Hayden mod `structure.c:74`); bulge same form with A (`bulge.c:167`); disk Σ =
  M_DISK/(2πH²)e^{-R/H}, sech²(z/Z0) (`disk.c:288`); gas Σ GasD 0: H, 1: GasAl·H
  (`gas.c:89-100`); gas vertical from hydrostatic, no analytic. MakeGalaxy G from
  GRAVITY 6.672e-8, kpc / 1e10 Msun / km/s (`init.c:20-26`, `globvars.h:13`).
- IC figures: one combined figure (user, 2026-11-17), new command `amms ic-plots`
  (user, 2026-11-17).
- smc_test `Zmet0=0.032` is the MW template (~2x solar), not SMC.
- Open regeneration decisions: Zmet0, FactorForSofterEQS, halo truncation, V200's
  assumed h (ask Ethan for his dwarf too).
- **edwnb1 input verified 2026-12-16** (diff vs edw1 = OutputDir/File, MD, N_GAS, GasFraction).
  **No TREECOOL needed:** the read is under `#ifdef IONIZETABLE` (`makegalaxy:cooling.c:833-835`),
  not set in the Makefile; edw1's log has no "ionization table" line (checked 2026-12-16).
  Binary check: `strings MakeGalaxy_new | grep -c TREECOOL` → 0. (I once claimed otherwise.)
- **Obsidian IC notes wanted (user 2026-12-16):** per-IC note with parameter-choice table
  linking Zotero paper notes (`[[citekey]]`, `Files/Papers/`), motivated by the upcoming own
  LMC IC. **Settled:** `Research/AMMS/ICs/<tag>.md`, `type: ic`, no hashes/counts (derivable);
  created via `Templates/Scripts/new_ic.js`; notes exist for edw1, edwlr1, edwnb1. IC-dir README stays as the on-Puma, group-readable record.
