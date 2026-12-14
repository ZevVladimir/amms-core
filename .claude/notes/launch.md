# Launch (TAMU HPRC, ACCESS) — facts

Read before proposing anything for Launch. HPRC docs 403 to Claude's fetcher → facts come
from user-pasted shell output / doc text. Mark anything not seen in output as unverified.
Campaign context: `scaling.md` (Puma 2-node failure moved node-count points here).

## Access
- OnDemand portal terminal works (direct ssh: unverified). Login host `llogin2.launch`
  (prompt `launch-login2`); `SLURM_CLUSTER_NAME` empty on login (expected outside jobs;
  compute-node value + hostname still to see → print both in `_mpi-test`).
- Login nodes capped at 8 cores. RHEL 8.10. User `u.zv365450`.
- Outbound ssh to Bitbucket works. Key `~/.ssh/id_ed25519_bitbucket` (SHA256:vrcg2Jq…,
  comment `launch`) added to Bitbucket by user 2026-12-08. First attempt failed: no
  `~/.ssh/config` existed (only `id_rsa` offered) and host is now `ssh.bitbucket.org`
  (see arepo-build.md). Login `id_rsa` = OnDemand-era key, not for Bitbucket.
  **Works 2026-12-08** via `~/.ssh/config` `Host ssh.bitbucket.org` + `IdentitiesOnly`.
  Launch auto-added the host key without prompting (ECDSA) → fingerprint unverified by ssh.
- Laptop `~/codes/arepo-smuggle` has only upstream's dead `"Puma"` systype (openmpi3-gnu8
  paths); the working one is on Puma's `puma-buildsystem` branch → get its diff from Puma.
  EasyBuild exposes `EBROOT<NAME>` — **verified** (GSL, HDF5 `1.14.5-gompi-2024a`, FFTW,
  hwloc, GMP under `/sw/eb/sw/`).
- Clone 2026-12-08: `~/codes/arepo-smuggle` (home = `/ztank/home/...`, 129 MB), single-branch
  `Arepo2-smuggle-mod`; upstream HEAD now `8cb9b5652` (SMUGGLE_REDUCED_METAL_YIELD) — ahead
  of d323be6. Local branch `launch-buildsystem` at d323be6485. `git checkout` does not move
  submodules → `git submodule update` after it (status `+` = mismatch).
- After `git submodule update`: same submodule commits (`safeintegral` 49441eb) → d323be6 pins
  what upstream HEAD pins. `git diff d323be6485 --stat` = systypes.make only (+29). Launch
  block = Puma block with `EBROOT*` + explicit GMP `-I/-L`; `Makefile.systype` = `SYSTYPE="Launch"`.
- **Modules don't persist across OnDemand sessions / login nodes** (login1 vs login2):
  `ls $EBROOTGSL/lib` → `/lib` = empty var. Empty EBROOT* makes the systype `-I/include`
  silently → guard with `$(error ...)` in the systype; always load modules in the build shell.
- **Layout (user, 2026-12-09):** same shape as Puma under user scratch:
  `/scratch/user/u.zv365450/sims/benchmarks/smc-scaling/<bench_id>/`; `ics/` alongside.
- **First build 2026-12-10 OK** into `<B>/_build-test` (`make -j6`, login cap 8 cores across
  all logins): sha256 `4c519757…`, 6.8 MB; `ldd` → `/sw/eb/sw/{HDF5/1.14.5-gompi-2024a,
  GSL/2.8-GCC-13.3.0,GMP/6.3.0-GCCcore-13.3.0,OpenMPI/5.0.3-GCC-13.3.0}` — runtime needs the
  same modules loaded. First binary was from a dirty tree → **rebuilt clean 2026-12-10** on
  commit `45450a5dd` (`launch-buildsystem`, +31 = block + guard at systypes.make:1663):
  sha256 `d319d894bfe8462550f0c46f83703768fe2ab3a7fe5a9d898c734d008fa2f365`. `_build-test/Config.sh`
  diff-identical to run #1's (`puma-ref/` holds Puma's Config.sh, param.txt, env.sh).
- `filexfer.hpc.arizona.edu:22` reachable from Launch login → rsync pull from UA (Duo).
- Bitbucket ED25519 host key `SHA256:ybgmFk…3SM` seen identically from Puma and a personal
  machine → genuine.
- Helpers in `/sw/local/bin`: `myproject`, `showquota`, `clustername`, `maxconfig`,
  `cpuavail`, `jobstats`, `pestat`, `badnodes`, `myjob`, venv helpers (`create_venv` …).

## Allocation (2026-12-08)
- **One account: `166776230368`, FY2027, 10,000 SU, PI Ethan Jahn** (not gbesla). Default Y.
  QOS `normal`. Every SU decision is a large fraction of the pool → state SU cost up front.
- SU = effective core-hour; exclusive = whole node billed (from earlier notes; docs page on
  charging not yet seen).

## Slurm
- Partitions: `cpu` (default) lc[01-35], 35 nodes; `gpu` lg[01-10]. Both MaxTime 2-00:00:00.
  `cpu` **MaxNodes=4**, OverSubscribe=NO.
- cpu node: **192 cores, CPUEfctv=192** (no CoreSpec, unlike Puma's 94/96), 2 sockets,
  **RealMemory 380000 MB ≈ 1979 MB/core**. Genoa. Nodes are shared by default (saw
  CPUAlloc=160 of 192) → use `--exclusive`.
- Task counts: n0192 (1 node), n0384 (2), n0576 (3), n0768 (4 = max).

## Memory trap (AREPO)
`arepo-smuggle:src/system/system.cc:1340` terminates if MaxMemSize > node memory / ranks on
node. Run #1 has MaxMemSize 4500 → at 192 ranks needs 864 GB > 380 GB → **fails at start**.
Must lower to ≲1800 (compute-only param change, recorded in `changes`). Run #1 peak without
generic buffers 586 MB/task (arepo-output.md), so 1800 should fit — confirm in `_smoke`.

- **Memory request is mandatory.** `maxconfig` max per cpu node: 192 cores, `--mem=371G`
  (= 1978 MB/core), 2 days. Default looks like ~1178 MB/CPU (node showed AllocMem 188416 for
  160 CPUs) → MaxMemSize 1800 would exceed the cgroup → always `--mem=371G` with
  `--exclusive`. MemTotal 386,011 MB (2010 MB/core) — AREPO's check passes at 1800.

## Filesystems (showquota, motd)
- `/scratch/user/u.zv365450` 1.0 T, 250k files. `/scratch/group/p.phy260261.000` 5.0 T,
  500k files (group ≠ allocation account number).
- `/home` on NFS `/ztank` (2 PB fs; personal quota unknown). **Home: nightly backups only.
  Scratch: not backed up, "not meant for long-term storage"** (motd). Purge policy unknown.

## Transfer
- TCP 22 to `hpc.arizona.edu` open from Launch login → pull from UA with rsync/scp
  (Duo prompt in the interactive terminal). Globus still unchecked.
- **2026-12-14: 3 bad passwords from launch-login2 → filexfer refuses port 22 from Launch**
  (laptop still connects → IP block on Launch only, duration unknown; several hours so far).
  Stop at the 2nd `Password:` prompt. If it persists: UA HPC support ticket.
- User's pastes sometimes include the shell prompt → first command of a block errors
  (`clustername` never ran 2026-12-08). Ask for prompt-free paste when output is missing.

## Software (Lmod/EasyBuild; libs visible after toolchain load)
- foss 2022a–2025b; OpenMPI 4.1.4–5.0.10; HDF5 1.12.2–1.14.6; GSL 2.7/2.8; GMP 6.2.1/6.3.0.
- Build set **confirmed loads together (2026-12-08):**
  `module load foss/2024a HDF5/1.14.5 GSL/2.8 GMP/6.3.0` → GCC 13.3.0, OpenMPI 5.0.3,
  PMIx 5.0.2, PRRTE 3.0.5, UCX 1.16.0, libfabric 1.21.0, hwloc 2.10.0, FFTW 3.3.10 (+MPI).
  Closest to Puma's gnu13 + openmpi 5.0.5. `clustername` → `launch`.
- Python 3.11.3 / 3.11.5 (no 3.11.4 → lock would be `launch-py3.11.5`), 3.12–3.14 exist.

## MPI launch
- `srun --mpi=list` → none, cray_shasta, pmi2 — **no pmix**. OpenMPI 5 has no PMI2 support,
  so `srun ./Arepo` can't wire up OMPI 5 ranks → **launch with `mpirun`** (PRRTE starts its
  daemons through Slurm). `srun` only for non-MPI per-node commands.
- `OSU-Micro-Benchmarks/7.4` loads with foss/2024a.
- **`_mpi-test` 2026-12-10 (lc31+lc32): interconnect healthy.** Compute nodes
  `lcNN.launch`, `SLURM_CLUSTER_NAME=launch` (login `lloginN.launch` → hostname suffix
  `.launch` covers both). UCX sees `mlx5_0:1` InfiniBand (rc/dc/ud_mlx5) + `ib0`, `eno8303`.
  Inter-node osu_latency 1.20 µs (1 B), osu_bw 12.34 GB/s (≈ HDR100 line rate). The
  `osu_alltoall` step never ran: **PRRTE's mpirun parsed the app's `-m` as its own option**
  → app args starting with `-` need `mpirun sh -c 'exec app -m ...'`. AREPO's args
  (`param.txt [flag] [snap]`) are unaffected. 384-rank collective test deferred to `_smoke`
  (AREPO's healthtest at 384 ranks = the Puma failure point).
- edw1 IC at `/scratch/user/u.zv365450/ics/ethan_dwarf_1e6/ics_dwarf_live_1e6-with-grid.hdf5`,
  sha256 `efcaf95e…` verified 2026-12-10. Run #1 energy.txt in `_build-test/puma-ref/`.
- `_smoke` design: run #1 param.txt + `MaxMemSize 1800`, `TimeLimitCPU 900`, and
  `NumberOfGlobalTimestepsToStopAfter 300`. **Wrong assumption:** it counts only *global*
  steps (HighestActiveTimeBin == HighestOccupiedTimeBin, `arepo-smuggle:src/main/run.cc:195`),
  not every step → never fired; TimeLimitCPU (0.85×limit, `run.cc:991`) stopped it. No
  every-step cap exists; for fixed-length tests use TimeMax or TimeLimitCPU.
- **`_smoke` #1 (2026-12-10) died at InitCool:** `TREECOOL_ep` missing (param `TreecoolFile`,
  run-dir relative; `cooling.cc:1042`). Healthtest runs earlier (`begrun.cc:161` vs InitCool
  `:380`) → 384-rank healthtest presumably passed (confirm via `HEALTHTEST` lines in .out).
  Lesson: copying param.txt is not copying a run — list the reference run dir for every input.
  Repo ships `data/TREECOOL_ep` (+ example copies); use run #1's own copy, sha-compared.
  **Run #1's TREECOOL_ep = repo `data/TREECOOL_ep`**, sha256 `987f05c5…5130`.
- **384-rank healthtest PASSED (smoke #1):** internode 11450 MB/s/pair (3.3% var), intranode
  3768 MB/s/pair, full hypercube 452 MB/s/pair (58% var, all pairs at once). CPU perf 0.570 s
  15.8% var; a second CPU line 0.954 s **49.5% var** (worst Task 346, on lc32) — watch whether the
  same task/node repeats in later runs (bad core?) before reading anything into it.
- **Smoke #2 (2026-12-10) PASS on validity:** clean exit, no error/UCX lines, **t=0
  energy.txt line identical to run #1**, healthtest internode 11.8 GB/s/pair (1.5% var).
  CPU-perf variation flipped: line 1 44.9% (worst Task 343, node 1), line 2 13.7% — smoke #1
  had 15.8% / 49.5% (Task 346). Worst ranks 343/346 both on node 1 but not repeatable → noise
  so far. "Code run 860 s" − restart I/O 94 s ≈ 766 = 0.85×900 → **stopped on TimeLimitCPU, not
  the 300-step cap** (confirmed: `output/cont` + "reaching time limit"). Every
  stopflag writes restart files (`arepo-smuggle:src/main/run.cc:1007`): ~20 GB, 94 s at
  218 MB/s on scratch. Delete `_smoke/output/restartfiles` after reading.
- **Early-time speed, smoke vs Puma smoke (same IC/config; cpu.txt `total` cumul.):**
  Launch 384 tasks: init 128.6 s, step 1121 at 766.8 s → 0.569 s/step.
  Puma 94 tasks (`run_smoke.sh`, 1 node): init 180.2 s, step 994 at 1355.0 s → 1.182 s/step.
  → 384@Launch ≈ 2.1× faster per step at 4.1× cores ≈ 2× core-h/step (≈0.061 vs 0.031).
  Mixes cluster + task count, startup transient only (worst-scaling window: Puma E=0.69 at
  0–5 Myr) → pessimistic; matched-step compare + sim time reached still to check.
  `Largest Allocation` lines are in `output/memory.txt`, not stdout (`codes/arepo.py:read_memory_peak`).
- `puma-ref/` (run #1 dir top level, rsync'd 2026-12-10) has run.sh, run_smoke.sh,
  usedvalues, WARNINGS, uses-machines.txt, Puma smoke logs. My `--exclude output/` missed
  `output_smoke/` → pulled 9.4 GB of Puma smoke restartfiles (delete). Run #1's Puma dir still
  holds those restartfiles (cleanup candidate on /xdisk; user's call).
- `srun` steps inside a job inherit the job's task count → give `--ntasks` explicitly.

## Published specs (for citing; web, 2026-12-11)
hprc.tamu.edu pages 403 to Claude's fetcher → HPRC facts come from search snippets only;
support.access-ci.org/documentation/resources/tamu-launch read in full.
- ACCESS page: 45 Dell nodes (35 CPU, 10 GPU), 2× AMD EPYC 9654 (Genoa) = 192 cores/node;
  CPU 384 GB, GPU 768 GB + 2× A30 24 GB; Slurm; default 1024 MB/CPU; $HOME 10 GB/10k files
  (backed up), $SCRATCH 1 TB/250k (not), $PROJECT 5 TB/500k, purged 90 d after allocation
  expires. No direct SSH, OnDemand only; US-academic only. Catalog says GPU use is the main
  purpose (relevant if a proposal asks for CPU time).
- HPRC hardware page (snippet): 8,640 cores, RHEL 8, HDR100 InfiniBand (one switch), 436 TFLOPS
  peak (consistent: CPUs ~332 + GPUs ~104). Storage conflicts: 2.2 PB usable / "2 PB ZFS NFS"
  / comparison table 3.3 PB → don't quote a number. Production "Dec 11, 2023" (wiki snippet only).
- Funding: NSF award 2232895 (CC* Regional Computing; PI Honggao Liu), hprc.tamu.edu/launch.
  Award abstract on nsf.gov not retrieved.
- Our measurements agree: 12.3 GB/s ≈ HDR100 line rate; MemTotal 386,011 MB.

## Still unknown
Home quota, scratch purge, SU charging for non-exclusive jobs, Globus collection, compute-node hostname / SLURM_CLUSTER_NAME.
