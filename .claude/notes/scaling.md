# SMC scaling campaign (planned 2026-12-02..07)

Read before proposing anything about benchmarks, scaling runs, CPU-cost estimates, Launch.

## Decided (user)

- Goal: trend-level cost per physics rung (DM+stars → SH03 → SMUGGLE), not exact numbers.
  LMC ≈ 10× SMC (Himansh's runs) until own numbers exist. LMC+SMC scaling later.
- **Reference runs = ordinary SIM_IDs**, 1 Gyr, 1 node = **94 tasks** (Puma standard:
  CPUTot 96 but `CoreSpecCount=2`, `CPUSpecList=0,48` → 94 schedulable; 96/node is rejected
  "Requested node configuration is not available"; confirmed 2026-12-07 — run #1's 94 was
  right, not accidental). Points: 94 / 188 / 282. SH03 reference = run #1. Production ~10 Gyr.
- **Scaling points = short windows** restarted from the reference run's settled snapshot
  (`mpirun ./Arepo param.txt 2 <snap>`; reads `OutputDir/SnapshotFileBase_NNN`,
  `arepo-smuggle:src/main/main.cc:309` → symlink the snapshot into the bench `output/`).
  Measure on cpu.txt `total` cumulative (field NF-1) between two times, not whole wall —
  but report total wall too. Proposal table + internal detail (timer split, memory).
- Strong scaling only; 1–2 nodes, 3 if 2 nodes still efficient. Noise: 1-node point ×3
  on SH03 only. Transient (from IC) at 1 and 2 nodes per physics.
- SH03 scaling Config/params identical to run #1 (compute only). New sims get STELLARAGE.
- Snapshot cadence: 100 Myr for reference/benchmarks; 5 Myr for production (≈1 GB/snap →
  ~2 TB per 10 Gyr SMUGGLE run — storage + proposal item). Restart files: production
  values (never fire in short windows).
- Layout: `<sims_root>/benchmarks/<campaign>/<bench_id>/`, dataset_id `bench_<campaign>`
  (reserve `bench` like `ext`), cluster **in** bench_id. Same metadata.yaml fields as sims
  (`parent`/`baseline` = reference SIM_ID, `changes`) + `benchmark:` {campaign, window,
  repeat}. Obsidian: plan note `Research/AMMS/Simulations/Plans/SMC Scaling Tests.md`;
  bench points as a table in the reference sim's note, no per-point notes.
- Proceed on edw1 as-is (30M halo); new IC set only if Himansh's resolution says so.
- DM+stars IC = regenerate (tag `edwnb1`), see `rules/ics.md`.

## Proposed, not yet confirmed

- bench_id `<cluster>-<physics>_n<NNNN>_<window>_r<k>` (`puma-sh03_n0096_settled_r1`),
  windows `settled`/`startup`. Identity parsed from the name (metadata.py is frozen; cpu.txt
  header gives CPUs), yaml carries only the why.
- Figure `$AMMS_PRODUCTS/bench_<campaign>/figures/scaling_<physics>.png` (**user 2026-12-14**,
  was `scaling.png`, which a second physics token would overwrite; existing edw1 figure →
  `scaling_sh03.png`; provenance is embedded in the PNG, no sidecar); tool `amms scaling-table`.
- Code: `ids.BenchID`, `config.paths.bench_root()`, `codes.arepo.read_cpu_series`,
  `analysis/scaling.py`, `tools/scaling_table.py`.

## Revised 2026-12-07 (user): full runs IC → 1 Gyr for the node-count points

User wants start-to-end runs so startup scaling is visible. Proposed: run #1 = 1-node
point; full 1 Gyr at 192 (≈12 h, ≈2.4k core-h at E≈0.8); 288 only if 192 efficient.
Full cpu.txt gives every window (startup/early/mid/late) per NTask → window-placement
question dissolves for those points. Sub-node (24/48) and noise ×3 stay short windows
(full 24-task run ≈ 80 h > 48 h limit; exclusive billing 96 cores). SMUGGLE: 1-node
reference first, 2-node full only after its cost is seen. snap_005 sits in run #1's
cheapest stretch (~19k steps/0.1 vs ~32k late) — don't use one mid window as "the" cost.

## Settled 2026-12-07 (user)

Campaign `smc-scaling`; bench_id `<cluster>-<physics>_n<NNNN>_<window>_r<k>`, k = repeat
of an identical config (noise), not a run counter. Physics token constant within a compared
set. Arepo binary copied from run #1 (sha256 `2027310b…` verified identical). IC symlinked,
hash checked at use. Keep snapshots, delete `restartfiles/` after confirmed done. 282 only
if E(188) ≥ 0.7 over the full run (user confirming with advisor). 24 tasks dropped; 48 kept,
low priority. B1–B5 as recommended (edwnb1 dir `ethan_dwarf_nbody/`, SIM_IDs
`smc_002_edwnb1_nbody`/`smc_003_edw1_smuggle`, tables `/groups/.../tables/smuggle/`, figure
`bench_smc-scaling/figures/scaling.png`, no Dataview). Short windows may be skipped.
Proposed 2026-12-07, awaiting confirmation: window token = Myr range `t<SSSS>-<EEEE>`
(`t0000-1000` for a full 1 Gyr run; user: a start-only token reads as "to the end"); run #1
joins the campaign via a symlink `puma-sh03_n0094_t0000-1000_r1 -> ~/sims/smc/smc_001_edw1_sh03`
instead of a rename (SIM_IDs never renamed: products/notes key on it).

## Run #1 wall vs time (cpu.txt `total`, 2026-12-07)

Init (step 0) 186 s. Cost per code-time unit 66.6k–78.7k s across the run (mean 72.2k;
early ~77k, late ~68k) → **flat to ±9%** although step rate varies 2×: cost per step falls
as steps get more frequent. Earlier "snap_005 underestimates by up to 40%" was wrong
(steps ≠ cost). Any 30 Myr window is representative to ~10%. 72162 s × 94 = 1884 core-h
per 1.0 code unit (1 Gyr = 1.0227 units → ~1927). `va` fails on compute nodes (no sshare);
run on junonia. 2026-12-07: PI standard 150,000 h (~149,960 remaining; group line says
gbesla used 3,060 h — counters disagree, unexplained); high-priority QOS `user_qos_gbesla`
420,480 h (~414k remaining) — not proposed for benchmarks without advisor OK. Campaign
cost is ~1–2% of the standard pool. Run #1 symlink created 2026-12-07.

## On hold

- Step rate varies ~2× over run #1 (2000 steps per 0.06 code units early/late vs 0.11 mid).
- Himansh's halo N / particle masses (user asking).

## Puma 2-node failure (user, 2026-12-08)

188-task (2-node) Puma point failed: inter-node communication (test in
`~/sims/benchmarks/smc-scaling/_roce-test`; suspected known Puma RoCE issue). Node-count
scaling moves to Launch: bench points `launch-sh03_n<NNNN>_t0000-1000_r1` (user, 2026-12-08),
full IC → 1 Gyr at 1 and 2 nodes. Gated plan: recon → build → `_mpi-test`/`_smoke` → submit.
Obsidian: `Research/HPC/{HPC,Launch}.md` (HPC.md resolves existing `[[HPC]]` links).

RoCE test job 24996985 (r3u08n1+r3u18n2, `_roce-test/roce-test.slurm`, 188 tasks, openmpi5
5.0.5 + ucx 1.20.1): `UCX_NET_DEVICES` unset / `bnxt_re0:1` / `bnxt_re1:1` all abort
identically (exit 134) 15–28 s in: UCX `libuct_ib` fatal log → abort inside
`ucp_worker_progress` under `PMPI_Sendrecv`, `output/` empty (startup, likely the healthtest).
Device choice is irrelevant → RDMA path itself. Error (all 3, `out` line 163):
`rc_verbs_iface.c:124 send completion with error: transport retry counter exceeded
[... vendor_err 0xa]` → connection set up (out-of-band) but RC packets never ACKed by the peer.
Follow-up job 25020648 (gid3 + tcp) submitted 2026-12-09.
**Closed 2026-12-10 (user): multi-node on Puma is not possible**; no more Puma network
debugging. User expects Lynx to support multi-node (unconfirmed). Does not by itself reopen
"node-count scaling on Launch" (2026-12-08): Lynx vs Launch for the 2-node points is the
user's call. Cross-cluster E is invalid → a Lynx 2-node point needs a Lynx 1-node reference.
**Lynx not in service yet (user 2026-12-10, "hopefully a few months")** → parked; don't raise
Lynx again until the user says it's up. Recon commands for then: sinfo/scontrol CPUTot +
CoreSpec, `module avail openmpi ucx gnu`, `ibv_devinfo` link_layer, then a 1-config
`roce-test.slurm` healthtest. Next (proposed 2026-12-09): one job testing
`UCX_IB_GID_INDEX=3` and `UCX_TLS=tcp,self,sm` + `ibv_devinfo` per node; then fix in env.sh or
ticket to UA HPC. TCP-only 2-node runs are not valid scaling points.

Launch cluster facts (allocation, nodes, memory trap, modules): `launch.md`.

## Restart test + naming (2026-12-09)
User OK'd renaming the 47 point → `t0000-0300` for a 2-segment flag-1 restart test (TimeMax
0.3068, seg A TimeLimitCPU 7200). **Settled 2026-12-09 (user):** window token = **sim-time
extent of the dir's logs**: start = TimeBegin (0000 from IC or an in-place flag-1
continuation; SSSS for a flag-2 start from a snapshot, new dir, `parent`), end = time reached.
Rename only between jobs. (The "after keyed → new dir" half is superseded 2026-12-14, see
"Same-simulation vs variant".) Slurm `.out/.err` keep the submitted name.
Restart count lives in metadata.yaml, not the name. Bench table rows pasted into the reference
sim's Obsidian note (user, 2026-12-09) → bench_ids in it are now keyed (rule 2).

## Puma half-node point: `puma-sh03_n0047_t0000-0200_r1` (job 25001996, done 2026-12-09)
IC → 0.2045, 47 tasks, shared node (AllocCPUS 47, r3u31n2). cpu.txt logs **every step** in
both runs (the "every 2000 steps" above is wrong) → matched-time compare, no interpolation.
T47 24139 s vs run #1 T94 16118 s at t=0.2045 (7226 vs 7368 steps). **E(94 vs 47) = 0.75**;
by window: 0.69 (0–5 Myr) → 0.70–0.73 (5–50) → 0.75 (50–100) → 0.77 (100–200). Init 215 vs
186 s (doesn't scale). Steady cost 0.1–0.2045: 121.6k s/unit @47 = 1587 core-h/unit;
78.7k @94 = 2054 core-h/unit. Run #1 @0.2045: treegrav 56.9%, of which **treebalsndrcv
27.0% of total** = wait at the reductions after the top-level walk
(`arepo-smuggle:src/gravtree/gravtree_mtng.cc:543-560`) → gravity load imbalance is the
first suspect; bench's subtimers not yet seen. Healthtest comm-variation warnings (~0.2)
in run #1 too → not a sign of the shared node. Memory 1233 MB/task w/o generic (≈2× run #1).
`stars_vs_sfrtxt` FAIL 0.11%: last energy row is t=0.1949; one large sfr step is ~2.9e-6
code (0.1% of total) → likely one-step offset vs a relative tol; unconfirmed.

## Comparison window → 0–500 Myr (user, 2026-12-14)
Sheet compares on 0–500 Myr, not 0–200. Needs edw1 n0047 to 500 → **this is the restart test**
(the 12-09 2-segment plan), **in place** (rule below). Seg A TimeLimitCPU 14400 (stops ~300 Myr),
seg B 36000; rename → `t0000-0500` after B. Seg A = job 25048033 (submitted 2026-12-14; diff vs
`.seg0` copies = exactly TimeMax, TimeLimitCPU, --time, ` 1`). Confirmed on disk: restart.0 written
2 s after snap_002 + end (final-time restart write). Seg A done: COMPLETED 03:25:36 (= 0.85·14400
+ restart write), clean self-stop at t=0.31354 (~307 Myr), snap_003 written, no `end`, "All
restart files written successfully", cpu.txt monotone. ~31 Myr/h. Sheet: user added an IC column; no node-use column,
no n0188 row.

**Same-simulation vs variant (user, 2026-12-14; supersedes the 12-09 "keyed → new dir" rule;
user expects to iterate).** Restart changing only run control (TimeMax, TimeLimitCPU,
CpuTimeBetRestartFile, ResubmitOn, TimeBetSnapshot/Statistics, SnapFormat, Slurm script) = same
sim: same dir, same ID, one note, segments recorded in metadata.yaml (`notes` line per segment
until a field is designed). Changing any re-read accuracy param (ErrTol*, Min/MaxSizeTimestep,
TypeOf*Criterion, MaxRMSDisplacementFac; `arepo-smuggle:src/io/restart.cc:228-245`), Config.sh or
binary = variant: new dir + ID, `parent`, own note. Bench window token: rename between jobs after
the extension, fix refs by hand; SIM_IDs never need it.

## Launch set decided 2026-12-10 (user)
- **Resolution stays edw1** (30M halo) → directly comparable to Puma runs. The 2026-12-08
  "lower halo res to Himansh's" proposal is not taken for this campaign.
- **Half node = shared node** (no `--exclusive`, `--mem-per-cpu=1978M` = proportional
  share). Same methodology as Puma's n0047 point (also shared). Neighbour noise accepted;
  log `CPUAlloc` at start/end. Full/2-node points `--exclusive --mem=371G`.
- bench_ids `launch-sh03_n{0096,0192,0384}_t0000-0500_r1`; TimeMax 0.51135 (= 5 ×
  TimeBetSnapshot 0.10227 → last snapshot at TimeMax). Changes vs run #1: Launch binary
  (`d319d894…`, commit 45450a5dd on d323be6, foss/2024a), MaxMemSize 1800, TimeLimitCPU =
  wall s, TimeMax, NTask. Walls 24/16/12 h (96/192/384).
- Smoke-based estimate (edw1, 500 Myr): ~1.8k SU @384, ~1.2–1.5k @192, ~1k @96 if shared
  bills per core → ~4–4.5k of the 10k pool. Billing not yet visible: `myproject` showed 0 used
  after 3 test jobs (~100 SU expected) → accounting lags; recheck.
- **Submitted 2026-12-10 12:54:** n0096 job 434512 (lc20, shared: CPUAlloc 144/192 at start
  → 48 cores of neighbours), n0192 434513 (lc22, alone), n0384 434514 (lc[31-32]). At +2 min:
  225 / 17 / 0 steps (n0384 presumably still in init; smoke init was 129 s + healthtest).
- **Analysis (user, 2026-12-10):** Launch log copies (no snapshots/restartfiles/IC/binary) go
  into the Puma campaign dir `~/sims/benchmarks/smc-scaling/<launch bench_id>/` + a
  `MIRROR_OF` file naming the Launch path; analysis runs on Puma. **Build the scaling tool
  now** (`ids.BenchID`, `codes.arepo.read_cpu_series`, `analysis/scaling.py`,
  `tools/scaling_table.py` → `amms scaling-table`); user transcribes, Claude writes tests
  after approval. E only within a machine (ref = its smallest-NTask point); across machines
  compare core-h/Gyr. Window ends: reach rounded to whole Myr (TimeMax 0.51135 = 499.99 Myr).
- **n0192 + n0384 done cleanly** (checked 2026-12-10/11): `end`, 6 snapshots, Time 0.51135,
  empty .err, nodes at full load at end. n0192 14274 steps, n0384 14136 steps. Log-only copy
  (both) = 318.7 MB: cpu.txt every step + large job .out (run #1's .out was 97 MB).
- **Tool transcribed + tests written 2026-12-11** (`tests/test_scaling.py`, BenchID block in
  `test_ids.py`, `read_cpu_series` block in `test_arepo.py`). Shared span = largest edge every
  run reached → with n0047 (t0000-0200) in the set, headline + figure E are 0–200 Myr; Launch
  E over 0–500 needs a Launch-only `--no-fig` call. Mirror n0094 is the run #1 symlink.
- **Results 2026-12-11 (`amms scaling-table`, init excluded; pins reproduced: Puma E 0.75,
  100–200 core-h/Gyr 1620/2103).** Wall 0–500 Myr: 7.86 / 4.78 / 3.82 h (96/192/384).
  E vs n0096 over 0–500: 0.82 (192), 0.51 (384) → 192→384 across nodes E ≈ 0.63, S 1.25 for
  1.6× SU. core-h/Gyr 0–500: 1510 / 1835 / 2932. Per core ≈ Puma: half-node 1551 vs 1562
  (0–200), full-node 1800 vs 1960 (200–500). Full Launch node ≈ 2.1× run #1's speed (104 vs
  48.8 Myr/h). E(0–5 Myr) poor at 384 (0.32): startup transient. treegrav share rises
  53.6→57.1→60.6%. Peano overrides 7/22/32 (run #1 17). Memory w/o generic 632/272/150
  MB/task. M* formed 7.13/7.13/7.11e7. Recommendation given: production on 1 full node (192);
  2 nodes only if wall-clock-bound. run-summary disk section is meaningless on mirrors (no
  snapshots/restartfiles copied).
- Memory at 384: 149.6 MB/task w/o generic (≈ run #1's 586 × 94/384) → 1800 is ample.
- Matched step 994 (t≈0.0102): Launch 384 671.4 s vs Puma 94 1355.0 s cumulative →
  2.02× incl. init, 2.16× excl. (542.7 vs 1174.8 s).

## Low-res set (user, 2026-12-11)
- 10× fewer particles in **every** component (keeps edw1's equal-mass design → extends,
  doesn't reopen, the 2026-12-10 "stays edw1" call). Same Config/params as the edw1 Launch
  set except resolution-dependent ones. Bulge removal NOT mixed in.
- **IC tag `edwlr1`** (settled), dir `ics/ethan_dwarf_1e5/` (proposed with it). Input =
  edw1's with N_HALO 3e6 / N_GAS 1e5 / N_DISK 2e4 / N_BULGE 2e3, new OutputFile.
- **bench_id physics token `sh03lr`** ("for now", user) in campaign `smc-scaling`:
  `launch-sh03lr_n<NNNN>_t0000-0500_r1`. No code change. One `scaling-table` call per
  resolution (E ref = smallest NTask per machine; mixing resolutions → meaningless E);
  compare resolutions via core-h/Gyr.
- Proposed points: Launch 48/96 shared, 192/384 exclusive, 0–500 Myr; optional Puma 94.
  Estimate ~500 SU (worst ~1k). Expect E(384) ≪ 0.51 (~17k particles/task at 192).
- **Silent trap:** `ReferenceGasPartMass` must be ×10 vs run #1 or AREPO refines gas back
  to high res; verify gas cell count ≈ 1e5 + grid in smoke. run #1's value: read from
  `<run dir>/param.txt-usedvalues` (run-dir root; the `output/` path I gave was wrong).
- **Softening stays 0.07 (user, 2026-12-11)** — isolates N/task as the only cost variable.
  Under-softened for ~5000 Msun particles (mass^1/3 → 0.15) → cost tests only, never
  physics runs. User wants this **noted explicitly**: put it in every point's `changes`/notes
  and the Obsidian bench table. A low-res production run would need its own reference.
- **Points settled 2026-12-14 (user):** Launch 48/96 shared, 192/384 exclusive; Puma 47
  shared + 94; all 0–500 Myr. Walls 8/6/4/4 h (48/96/192/384), TimeLimitCPU = wall.
  Staged submit: Launch n0192 first, check gas cell count (timebins.txt) at ~10 min, then
  the rest — no separate `_smoke`. Run ReferenceGasPartMass 5.96514e-07 (pending grid-log
  cross-check). Grid job 2026-12-14: SHIFT_BY_HALF_BOX applied (xmin_gas ≈ 81 > 0 → patch
  should skip the second shift); output file not yet present at first check.
- **n0192 lr submitted 2026-12-14** job 447991 (lc02). Gas cells 240,341 → 258,689 at step 1
  → 300,739 at t=0.165 (+25%; run #1 +13% early) → no refinement back to high res. Fast:
  t=0.165 at ~8.5 min, 3340 steps → ~30 min for 0–500 Myr; 4 h walls are ~8× too long.
  **Done clean:** COMPLETED 0:0, Elapsed 24:27 (≈78 SU), 6 snaps, `end`, Time 0.51135,
  **8884 steps** (edw1 n0192: 14274), Without Generic **46.4 MB/task** (edw1 272), node
  alone (CPUAlloc 192 start/end). n0096 job 448011 (lc05), n0384 448012 (lc[03-04]),
  started 11:24. filexfer push from Launch: 3 bad passwords → "Connection refused" block
  (lifted same day; mirrors on Puma 89–91 MB each + MIRROR_OF).
- **sh03lr results 2026-12-14** (`smc-scaling/scaling_table_sh03lr.md`, fig
  `scaling_sh03lr.png`; all 5 COMPLETED, 8747–8907 steps). E 0–500: Launch 192 0.73, 384
  **0.25 (S 0.98: 2 nodes no faster than 96)**; Puma 94 vs 47 0.70. core-h/Gyr 0–500:
  Launch 110/152/450, Puma 107/152 → per core Launch ≡ Puma. vs edw1 Launch (1510/1835/2932):
  13.7×/12.1×/6.5× cheaper (10× N × 1.6× fewer steps; per-step ~8.5×). 384 E rises 0.12→0.29
  over windows. Init Launch 26/26/60 s, Puma 44/50 s. Memory w/o generic: Launch 56/46/46,
  Puma 121/57 MB. `$AMMS_PRODUCTS` unset on Puma (machines.yaml fallback →
  `/xdisk/gbesla/zvladimir/products`); edw1 `scaling.png` rename to `scaling_sh03.png` pending.
  **Corrected 2026-12-14:** edw1 n0047 ran **exclusive** (`run.sh` `--exclusive --mem=0`,
  mtime 18:30 before its 23:01 start; MaxMemSize 9000) — the "shared" claim above is wrong.
  Low-res Puma 47/94 copied from it, both exclusive; run #1 vs n0047 param differ only in
  TimeLimitCPU/MaxMemSize/TimeMax. Its run.sh also
  hardcodes `--chdir=<xdisk>/.../puma-sh03_n0047_t0000-0200_r1` → copies must rewrite it.
  **n0048 dropped (user, 2026-12-14)**: matches the edw1 Launch set 96/192/384 (E ref n0096).
  Walls n0096 2 h, n0384 1 h.
- IC dir mirrors `ics/ethan_dwarf_1e6/` (run_make_dwarf.sh, run_grid.sh, grid param,
  Config_makegrid.sh, build_commit.txt, sha256.txt, sanity/). User wants an Obsidian how-to
  for MakeGalaxy → arepo_grid; needs Puma's scripts pasted first (2026-12-11).
- Laptop copy of the arepo_grid param (`~/smc/ics/make_ics_from_ethan/arepo_grid/
  parameterfiles/grid_dwarf_live_1e6.txt`) has ReferenceGasPartMass 6.3345e-07 (≈10×
  edw1 gas mass) and MinimumDensityOnStartUp 5e-10 vs run #1 1e-10 — may not be what
  produced edw1 on Puma; check Puma's copy before reusing.

## Revised 2026-12-08 (user) — supersedes the full-1-Gyr node-count plan where they conflict
- Length ~500 Myr (window token `t0000-0500`; TimeMax 0.5114 code units = recorded change).
  Cost per code time is flat ±9% (run #1), so 500 Myr loses little.
- Points: half node (96) → full (192) → 2 nodes (384) on Launch. **3 nodes dropped** (cost).
  Half node under `--exclusive` bills the whole node for ~2× wall → priciest point; cheap only
  if non-exclusive jobs bill per core (unknown) — and then neighbours add noise.
- **Proposed: lower halo resolution to match Himansh's** (cuts cost; run #1 is the only
  high-res run, new low-res reference goes on Puma 1 node too). Conflicts with the edw1
  equal-mass design note in `rules/ics.md` — raised with user. Matches the earlier condition
  "new IC set only if Himansh's resolution says so". Scaling must be measured on the
  resolution that goes to production: decide resolution before spending Launch SUs.
- Himansh's latest ICs + Gadget-4/makegalaxy params/configs: `/xdisk/gbesla/group/lmcsmcmw36/`
  (Puma). His Table 1 (Rathore 2026b) except: SMC halo mass 1.796e10 (not 1.995e10), halo
  softening 0.05 kpc (not 0.08). Same 1.796 as `smct1`'s halo (500k DM → ~3.6e4 Msun/particle)
  → smct1 may be his SMC at his resolution; unverified. Dir holds `ics_smc.hdf5` (51.6 MB,
  mode 640), `ics_lmc.hdf5`, `ics_lmc_smc.hdf5`, `ics_lmc_smc_mw.hdf5` (2.8 GB), subdirs
  `gadget4/`, `makegalaxy/` (params live there, not top level).

## Storage multipliers (measured 2026-12-15) — separate from CPU `gal_mult`
- Snapshot size ∝ N, CPU isn't: sh03lr vs edw1 `snap_005` 100.9 vs 973.2 MB → **0.104**
  (CPU ratio 12–14× at 96/192, 6.5× at 384). Snapshots are `snap_NNN.hdf5`.
- Himansh's lmcsmcmw36 ICs are **gas-free** (types 1 halo, 2 disk, 3 MW bulge, 5 BH).
  N: SMC 0.5M+1.044M, LMC 4.4M+7.2M, LMC+SMC = exact sum, MW adds 25M halo + 5M disk + 1M
  bulge. Bytes/particle differ by file (SMC 33 B, LMC 60, combined 64) → **never use IC
  byte ratios** (gave 13.5/16.3/54.8, wrong).
- Masses (1e10 Msun): halo SMC 3.59e-6, LMC 4.01e-6, MW 4.00e-6; disk SMC 4.95e-8, LMC 5e-8,
  **MW disk 1.198e-6 (24× coarser)**, bulge 9.95e-7. → count ratios LMC 7.5, LMC+SMC 8.5
  valid (equal mass); MW+LMC+SMC 28.6 only at Himansh's coarse MW disk (~106 at 500 Msun).
  Hydro multiplier unknown (gas cell counts not in these ICs).
- Sheet review 2026-12-15 (user: no edits): `SMC-Scaling Sims` J uses ×30 not ×12 (J,K 2.5×
  high); G11 0.81 is a copy of row 5 (S/E/N imply ~0.59 h); N2–N3 are 100–200 Myr pins
  (0–500 gives 2008 for run #1); Puma 47 rows ran exclusive → billed 94.

**2026-12-17 (user):** smc_003 became a Jahn+23 reproduction (h=0.7, Ethan's params,
baseline null), not a run #1 + SMUGGLE variant → it is not a clean SMUGGLE cost rung vs
run #1. Details: `smuggle-config.md`.

## smc_002 (edwnb1 DM+stars) decisions + run #1 timer split (2026-12-16)
- User agreed: IC file `ics_dwarf_nbody.hdf5`; smc_002 = run #1 Config/params minus gas only
  (`baseline: smc_001_edw1_sh03`), + EVALPOTENTIAL/OUTPUTPOTENTIAL (recorded change); run #1's
  `run_make_dwarf.sh` had `--account=ejahn` → gbesla for new jobs. User wants the not-1:1
  limitations logged explicitly (IC dir README for IC facts, smc_002 `changes`/`notes` for the
  comparison — proposed, awaiting user).
- Run #1 cpu.txt final (73761 s, 94 tasks): gas-only timers = voronoi 14.0 + hydro 2.3 +
  sfrcool 1.2 + ngbtree 0.5 + refine/derefine 0.6 = **18.6%** (mesh build ≫ fluxes). Mixed:
  treegrav 58.2 + domain 15.7. All-particle: drift 2.7, peano 1.6, restart 1.3, treetimesteps 1.0
  (**gas-only**: `TREE_BASED_TIMESTEPS` = gas signal-speed criterion, `arepo-smuggle:src/time_integration/timestep.cc:94` → floor 19.6%). → smc_002 predicted ≤ ~81% of run #1; lower = indirect gas cost
  (28,727 steps driven by gas timebins).
- **smc_002 smoke (job 25079320, 2026-12-17, `~/sims/smc/_smoke_edwnb1`, 94 tasks):** 0→0.01 in
  **32 steps** (run #1 ≈ 994 to 0.0102 → gas drives ~30× the step count). total 422.9 s, init
  81.3 s, restart write 19.9, i/o 6.1 → ~316 s per 0.01 steady → est. ~9 h for 1 Gyr (≈0.44×
  run #1's 20.5 h; first-window estimate, unverified). treegrav 86.8%. energy.txt t=0 masses =
  header; Epot −6796.83 (EVALPOTENTIAL OK); 2K/|W| 1.014; usedvalues = param.txt (no defaults).
  Snapshot 923 MB (double + potential); one restart set 4.0 GB. Needed `env.sh` copied with
  run.sh (first submit died: libhdf5.so.310 not found).
