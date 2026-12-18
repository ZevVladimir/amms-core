# Rathore Gadget-4 reproduction with AREPO (started 2026-12-16)

Read before proposing anything about rerunning Himansh's lmcsmcmw36 ICs.

## State (2026-12-17) — resume here
- **smc_004_hrsmc1_nbody done** (job 25076835, COMPLETED): 36 snaps, 6633 s on 94 tasks
  = 173 core-h for 7 units (24.7 core-h/unit, 1.544M particles); treegrav 95.3%, domain
  3.9%, i/o 0.1%; 8192 steps, finest dt 0.836 Myr; sacct MaxRSS 48.5 GB (batch step, one
  node). All checks pass. WARNINGS = 2× healthtest comm variation 0.21/0.22 > 0.1 (startup,
  harmless). **E_tot drift levels off:** +4.6e-4 of |E0| by t=0.5 (relaxation: 2K/|W|
  0.976 → 0.997, = the smoke "rate"), then ~+2.5e-4/unit, +2.2e-3 at t=7; 2K/|W| 0.996–1.000
  throughout. Stable. run-summary fixes for N-body (nan baryon row, "0 cells", Myr rounding,
  + E_tot drift row) proposed 2026-12-17.
- **`mwlmcsmc_001_hrmwlmcsmc1_nbody` SUBMITTED 2026-12-17, job 25079191** (Puma 1 node, 94
  tasks, 96 h; ic_tag PASS; param fixes verified). Accuracy test job 25079208 in
  `_smoke_hrmwlmcsmc1` (ErrTolForceAcc 0.0005, TimeMax 0.001): compare t=0 Epot with
  −4,381,010 (ours @0.005) / −4,386,168 (Gadget-4). Then delete its snap_000.
  First try died: TimeMax must be > MaxSizeTimestep (`check_parameters`, parameters.cc:3421)
  → TimeMax 0.01. **Result: Epot(t=0) −4,386,780 at 0.0005** (Gadget-4 −4,386,168, 1.4e-4
  apart; ours @0.005 was 1.3e-3 off) and E_tot 0→0.01 +1.1e-4 (vs ~1e-3 at 0.005) → the gap is
  AREPO tree accuracy; at the same nominal ErrTolForceAcc AREPO's potential is ~10× worse than
  Gadget-4's. **Decided (user 2026-12-17): keep production @0.005** ("same params, different
  code"); a tighter-tolerance `mwlmcsmc_002` only if the comparison quantities (orbits,
  projections, DM profiles) turn out to need it. Cost to t=9.8 Myr: 0.0005 = 37.0 Myr/wall-h,
  64 steps vs production 84.2 (early, incl. init) → ≤2.3× → ~80 h / ~7.4k core-h for TimeMax
  3 at 0.0005 (over 0.85×96 h; would need a longer --time or 2 segments). 0.001–0.002 cheaper,
  unmeasured. Production −1.31e-3 at t=0.058 = same as smoke @0.005 (reproducible).
  History:
  2026-12-17: Puma, TimeBetSnapshot 0.01 (user; 301 snaps ~1 TB, on his 0.005 grid). Run dir
  made, Config.sh = smc_004 + INPUT_IN_DOUBLEPRECISION (diff verified); smc_004 run.sh had no
  `--chdir`. Param edits proposed (TimeMax 3, ε 0.05 types 1–5, --time 96 h / TimeLimitCPU
  345600), then IC link, build, smoke `_smoke_hrmwlmcsmc1` (TimeMax 0.02).
  **Smoke 2026-12-17:** ran TimeMax 3 + TimeLimitCPU 3600 → stopped at 0.85 h, t=0.0738.
  84.9 Myr/wall-h → ~35 h for TimeMax 3 (early-time; run #1 smoke over-predicted ~2×).
  t0 masses pass (double read OK), peak 299 MB/task (6.6%), snapshot 2.80 GiB (→ ~0.85 TB
  at 0.01), restart set 5.7 GiB, treegrav 89%. **Smoke usedvalues had 16 projected snaps =
  TimeBetSnapshot still 0.2** → asked user to check $R param.txt + softening. **E_tot
  −1.36e-3 at t=0.074** vs his Gadget-4 +4.0e-5 at 0.10. Heads compared: Ekin t=0 equal
  (2079230 vs 2079233), **Epot t=0 differs 0.12%** (−4381010 vs −4386168) → static
  potential-evaluation difference, not evolution. After t=0.012 no trend, ±2e3 (1e-3) wobble;
  hypothesis: tree potential error at ErrTolForceAcc 0.005 (+ stale potentials of inactive
  particles at stats time) — unverified. Proposed: submit, plus a step-0 test at
  ErrTolForceAcc 0.0005 in parallel. Non-cosmo AREPO ignores SofteningMaxPhys
  (`arepo-smuggle:src/gravtree/grav_softening.cc:36-48`); self-term added back in
  `arepo-smuggle:src/logs/global.cc:270`. $R param.txt had TimeBetSnapshot 0.2 (comment
  only edited) and MaxPhys edits off by one line (Type0 0.05, Type1 0.08) — fixes asked.
  Original plan: Needs: Config = smc_004's + **INPUT_IN_DOUBLEPRECISION** (IC is float64); params
  from `param_lmc_smc_mw.txt` (= my first param.txt: ε 0.05 all collisionless, TimeMax 3);
  machine + cadence decided after smc_004's real cost (estimate ~41 h on 94 Puma tasks, ±2×
  → likely 2 flag-1 segments; his Gadget-4 took 45.1 h on 92 tasks). Run dir
  `~/sims/mwlmcsmc/<sim_id>/`; copied run.sh must not carry `--chdir`.
- Open with Himansh: iso SMC output location (snapshots + energy.txt) — without it smc_004
  is a cost/stability point only; which MakeGalaxy made hrsmc1 (likely puma9: has
  StellarFormationTime/Metallicity like smct1); `.parameters` output for ic-sanity budget.
- LMC / LMC+SMC N-body rungs: only if smc_004 → mwlmcsmc cost doesn't scale ~N.

## Decided (user)
- Goal: AREPO vs his Gadget-4 N-body on identical gas-free ICs; **not** a hydro check.
  Direct comparison = MW+LMC+SMC (only Gadget-4 output that exists); smc_004 = N-body cost
  point + stability check (2026-12-17).
- Tags (registered): **`hrsmc1`** = `ics_smc.hdf5` (c0aab800…0f27, 2026-12-16);
  **`hrmwlmcsmc1`** = `ics_lmc_smc_mw.hdf5` (e34410c8…5748, 2026-12-17). Dir
  `$D=/groups/gbesla/zvladimir/ics/rathore_lmcsmcmw36/` holds smc/lmc/lmc_smc/lmc_smc_mw ICs,
  `gadget4/` (Config.sh, param.txt ≡ param_lmc_smc_mw.txt, param_iso_{smc,lmc,mw}.txt,
  param_lmc_smc.txt), `makegalaxy/`, `sha256.txt` (all a-w; verify `-c`).
- Dataset ids: **`ext_rathore-mwlmcsmc`** (= `/xdisk/gbesla/group/lmcsmcmw36/gadget4/output/`);
  `ext_rathore-smc` reserved for the iso SMC output if found.
- His comparison list: LMC–SMC + LMC–MW distance and relative speed vs t; xy/xz/yz
  projections per disk (galactocentric axes) and DM density profiles per galaxy, each at
  10–20 equally spaced snapshots.
- metadata.yaml now carries **`sim_id`** (user 2026-12-17, both run dirs); fields: summary,
  sim_id, baseline, parent, machine, changes ([]), status, notes (lowercase), benchmark
  (bench points only).

## His Gadget-4 runs
- One Config.sh for all. Off: HIERARCHICAL_GRAVITY, FMM, PMGRID, ALLOW_DIRECT_SUMMATION.
  **MULTIPOLE_ORDER default 1 (monopole)** (`gadget4_puma9_source/src/data/constants.h:171`)
  = AREPO's tree order. RANDOMIZE_DOMAINCENTER = AREPO default under GRAVITY_NOT_PERIODIC
  (`arepo-smuggle:src/domain/domain_box.cc:141-158`).
- Combined (param_lmc_smc_mw): ErrTolForceAcc 0.005, ErrTolTheta 0.7, ErrTolIntAccuracy
  0.025, MaxSizeTimestep 0.005, MinSizeTimestep 2e-9, ε 0.05 all collisionless, TimeMax 3,
  snaps 0.005. Output 2.3 TB, 600 snaps, types 1,2,3,5. cpu.csv: 162,224 s on 92 tasks
  (~1413 core-h/Gyr); tree 72.6%, snapshot I/O 15.1%, domain 8.1%. energy.txt same 30-col
  layout as AREPO, every 0.1: E_tot +4.0e-5 (t=0.10), +4.8e-4 (t=0.20).
- **Iso SMC differs:** TimeMax 7, snaps 0.2, ε halo **0.08**, types 3–5 0.2 (disk 0.05). So
  the iso SMC is not exactly the SMC inside the combined run.
- LMC IC got an extra xy rotation (bar PA) by separate code (`makegalaxy/readme`).

## IC facts
- hrsmc1: NumPart [0, 0.5M, 1.044M, 0, 0, 1]; masses in MassTable (halo 3.6e4 Msun, disk
  495 Msun → 72:1, BH 185 Msun = tracer); float32, uint32 IDs. Same counts + halo mass as
  smct1 but a different realization.
- hrmwlmcsmc1: NumPart [0, 29.9M, 13.244M, 1M, 0, 3]; **MassTable 0 → `Masses` datasets**
  (sums = his energy.txt t=0 to 7 digits); float64, int64 IDs unique and < 2^32 (his
  32-bit-ID Gadget-4 ran); no HubbleParam attr (AREPO doesn't read it,
  `arepo-smuggle:src/io/snap_io.cc:1563-1567`). AREPO zero-fills a missing dataset with one
  log line (`arepo-smuggle:src/io/io.cc:1806-1812`); float64 read without
  INPUT_IN_DOUBLEPRECISION = silent float32 rounding.
- `amms ic-sanity --params makegalaxy/smcic_params.txt` fails loud: input file, not
  `.parameters`. Upstream-hash check only.

## AREPO setup (smc_004, source-verified)
- Config: NTYPES=6 VORONOI VORONOI_DYNAMIC_UPDATE SELFGRAVITY GRAVITY_NOT_PERIODIC
  EVALPOTENTIAL OUTPUTPOTENTIAL NSOFTTYPES=6 DOUBLEPRECISION=1 OUTPUT_IN_DOUBLEPRECISION
  HAVE_HDF5. **VORONOI without VORONOI_DYNAMIC_UPDATE fails to link** (`calculate_gradients()`
  only compiled under it, `arepo-smuggle:src/voronoi/voronoi_gradients_lsf.cc:23`).
  Template `arepo-smuggle:examples/isolated_galaxy_collisionless_3d/`; its
  INDIVIDUAL_GRAVITY_SOFTENING dropped. AREPO tree = monopole
  (`arepo-smuggle:src/gravtree/forcetree_walk.cc:616`).
- param: example + his values, 6 softening types mirroring his classes, BoxSize 1e5,
  TimeBetStatistics 0.01, TimeBetSnapshot 0.2 (user), TimeLimitCPU = wall.
- Smoke `~/sims/smc/_smoke_hrsmc1/` (job 25069111, ε halo 0.05 — pre-iso): 0→0.02 in 34.5 s on
  94 tasks; masses = header; 2K/|W| 0.976; E_tot +2.6e-4 per 0.01; snapshot 92.7 MB.
- Run #1's run.sh hardcodes `--chdir=<run #1 dir>`: every copy must drop it.
- `uquota` crashes on Puma (site script) → `df -h`.

## Vault conventions (user, 2026-12-16/17)
- Sim notes: Alt-S → `Templates/amms_sim.md` → `Scripts/new_sim.js`; NNN = max sim_id of
  that project over all `type: sim` notes + 1, never reused (dropped → `abandoned`); status
  planned/running/done/failed/abandoned. Frontmatter = metadata.yaml keys +
  `galaxies: <project>` + `ic: "[[<tag>]]"` + `machine: "[[puma]]"` (link; resolves
  case-insensitively to `Research/HPC/Puma.md`).
- IC notes: Alt-I → `amms_ic.md` → `new_ic.js`, `Research/AMMS/ICs/<tag>.md`; keys type ic,
  `ic_tag`, status, `galaxies`, `parent_ic`, generator. Body = why/quirks only.
- Ext notes: `Simulations/<project>/ext_<slug>.md`, `type: ext`, dataset_id, galaxies, ic,
  owner, code, location — no SIM_ID (keeps counters + release refusal intact).
- Plan note: `Simulations/Plans/Himansh Gadget-4 Reproduction (lmcsmcmw36).md`.
- `.obsidian/` has Syncthing conflict copies from 2026-12-01 (flagged, user's to clean).
