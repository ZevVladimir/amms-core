# HPC access, environments, traps

Read before proposing shell commands for Puma, venv/kernel changes, or env debugging.

## Access

- `ssh puma` → junonia via bastion. Submit jobs, tail logs, move files.
- **junonia has no Lmod** (shared submission node across clusters). Never run
  `bootstrap.sh`/`activate.sh` there — they print `assuming local machine`, a lie.
- **Compute nodes have Lmod and outbound internet** (pip works).
  `LMOD_PKG=MODULESHOME=/opt/ohpc/admin/lmod/lmod`, init `/etc/profile.d/lmod.sh` — the
  fallback in `bootstrap.sh` is correct. Build envs on compute nodes.
- `hpc-dev` (`~/bin/hpc-dev`) allocates a node via `~/bin/vscode-hold.slurm`, rewrites
  `~/.ssh/hpc-dev`, points `puma-dev` at it; VSCode Remote-SSH attaches there. Hold job
  name `vscode`; 1 node, 4 CPUs, 4 h, paid partition. **Windfall rejected deliberately**
  (preemptible) — don't suggest it. End with `scancel -n vscode`; never propose leaving
  one running; prefer `sbatch`.
- **New-machine setup: `github.com/ZevVladimir/ua-hpc` (private, `~/ua-hpc`)** — named
  2026-11-20 (not `dotfiles`: too generic; not `amms-*`: nothing project-specific; not
  `puma-*`: Lynx may come, `puma-dev` is the SSH alias). Being created 2026-11-20. Layout: README, `ssh/config.puma` (Included from `~/.ssh/config`),
  `bin/hpc-dev` (symlinked), reference copy `puma/vscode-hold.slurm`. Source of truth
  until pushed: machine `dhcp30-139` (`~/.ssh/config` inline blocks, `~/bin/hpc-dev`).
  Old `hpc-dev` bugs: `[[ -S glob ]]` never expands (never auto-opens VSCode); `squeue -t R`
  misses a PENDING hold job → submits a second one. A desktop hang once was a hand-copied
  `puma` block missing `ProxyJump`.
- SSH keys on shared home; Duo ~daily. Cluster VSCode settings are tuned against
  inotify limits — don't re-enable broad watching.
- **scrontab is not enabled on UA.**

## Environments

- `~/.venvs/amms` is controlled — **no foreign deps** (pygadgetreader may pin old numpy
  and make `env/locks/` lie). Its `activate.sh` purges modules → keep it in a different
  shell from a run's AREPO `env.sh`.
- `~/.venvs/legacy-gadget` (py3.14 module; kernelspec `~/.local/share/jupyter/kernels/legacy-gadget`,
  display `legacy-gadget (3.14)` — not `mypy14`, verified 2026-11-22): on a compute node,
  `module load python/3.14/3.14.2` → `python3 -m venv --upgrade-deps` →
  `pip install numpy matplotlib ipykernel` →
  `pip install git+https://github.com/jveitchmichaelis/pygadgetreader.git`
  (pyGadgetReader 2.6, pulls h5py). **No `--no-build-isolation`** (py3.12+ venvs lack
  setuptools → `BackendUnavailable`). numpy 2.x fine. Freeze at `freeze.txt`.
  amms-core installed with `pip install -e <repo> --no-deps`; `pydantic` added
  2026-11-12 (products need it). pip's "amms-core requires pandas/pyarrow" warning is
  harmless: nothing in `src/` imports either.
- `~/.venvs/arepo-tests` for AREPO's `test.py`.

## Puma standard nodes (scontrol, 2026-12-07)

96 cores, **94 schedulable** (`CoreSpecCount=2`, cores 0 and 48 — one per socket).
`--ntasks-per-node=96` → "Requested node configuration is not available". RealMemory
515765 MB, `DefMemPerCPU=5120`, partition MaxTime UNLIMITED. `sinfo %c` shows 96 — misleading.
`va` works on junonia only (compute nodes lack `sshare`). Dry-run submissions:
`sbatch --test-only ... --wrap=true`.

## Traps that already cost time

- UA default python is 3.6.8 → failed `module load` looks like a broken package.
  `bootstrap.sh` asserts the version.
- Failed `module load` ≠ absent `module` command (`command not found` = wrong node).
  Check `LMOD_PKG`/`MODULESHOME` and `/etc/profile.d/` before proposing an init path.
- A module-python venv breaks if the module isn't loaded: always `source env/activate.sh`.
- **Jupyter kernels bypass the shell**: VSCode execs `kernel.json` `argv[0]` directly,
  so `module load` never ran → `libpython3.X.so.1.0: cannot open shared object file`
  (loader error, venv is fine). Fix: `argv[0]` = absolute path to a `kernel-launch.sh`
  that sources Lmod init, `module purge && module load`, then **`exec`**s the venv python
  `"$@"` (without `exec`, interrupt/restart never reach python). Example
  `~/.venvs/legacy-gadget/kernel-launch.sh`. Decision: wrapper, not hardcoded
  `LD_LIBRARY_PATH` in `kernel.json`. An amms kernel would read `env/modules.txt`; not
  frozen. `ipykernel` also registers a broken duplicate `python3` kernelspec in the venv.
  **`python -m ipykernel install` rewrites `argv[0]` to the bare python** — found that way
  2026-11-22; re-point at the wrapper after any reinstall. VSCode "requires ipykernel" is
  this same loader error misreported, never run its pip fix. Pick the kernel under
  *Jupyter Kernel…*, not the *Python Environments* entry (bare python, always fails).
- pyGadgetReader `Could not determine file type by extension!` = file unreadable
  (permissions, leading space in path). `ls` first; never symlink to an invented extension.
- pyGadgetReader `sys.exit()`s on a missing particle type → `SystemExit` escapes
  `except Exception`. Catch `BaseException` or order types.
- Makefile recipes need literal tabs. Laptop has no `pip`/`ensurepip`.
- `os.replace` across filesystems (`/tmp` → `/xdisk`) raises `EXDEV`.
