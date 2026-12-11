"""
Pins strong-scaling arithmetic (amms.core.analysis.scaling) and the scaling-table tool's rules:
E only against the smallest-NTask point on the same machine, the dir name's NTask must match
cpu.txt, and TimeMax 0.51135 (499.99 Myr in kpc/(km/s) units) counts as reaching 500 Myr.

Synthetic runs have linear cumulative wall C(t) = init + rate * t, so every window's wall time and
E have closed forms.
"""

import numpy as np
import pytest

from amms.core.analysis import scaling
from amms.core.tools import scaling_table

# kpc/(km/s), h=1: 977.79 Myr per code time unit
USEDVALUES = {
    "UnitLength_in_cm": "3.08568e+21",
    "UnitMass_in_g": "1.989e+43",
    "UnitVelocity_in_cm_per_s": "100000",
    "HubbleParam": "1",
    "OutputDir": "./output/",
}
T_END = 0.51135  # code units; the Launch runs' TimeMax


# --- analysis.scaling ---------------------------------------------------------------------------


def test_wall_between_interpolates():
    t = np.array([0.0, 1.0, 2.0])
    c = np.array([100.0, 200.0, 400.0])
    assert scaling.wall_between(t, c, 0.5, 1.5) == pytest.approx(250.0 + 50.0 - 150.0)
    assert scaling.wall_between(t, c, 0.0, 2.0) == pytest.approx(300.0)  # init (C(0)) excluded


@pytest.mark.parametrize("t0,t1", [(-0.1, 1.0), (0.0, 2.1)])
def test_wall_between_outside_logged_raises(t0, t1):
    with pytest.raises(ValueError, match="outside the logged"):
        scaling.wall_between(np.array([0.0, 1.0, 2.0]), np.array([0.0, 1.0, 2.0]), t0, t1)


def test_efficiency_reproduces_puma_pair():
    # notes/scaling.md: 0-200 Myr, n0047 6.71 h vs n0094 4.48 h -> E 0.75
    assert scaling.efficiency(6.71, 47, 4.48, 94) == pytest.approx(0.749, abs=1e-3)
    assert scaling.efficiency(10.0, 96, 5.0, 192) == 1.0


def test_core_hours_per_gyr():
    assert scaling.core_hours_per_gyr(3600.0, 100, 0.5) == pytest.approx(200.0)


# --- tools.scaling_table --------------------------------------------------------------------------


def make_run(root, name, ntask, init, rate, cpus=None, t_end=T_END):
    """Bench dir with usedvalues and a cpu.txt whose 'total' is init + rate * t (t in code units)"""
    run = root / name
    (run / "output").mkdir(parents=True)
    (run / "param.txt-usedvalues").write_text(
        "".join(f"{k:<50}{v}\n" for k, v in USEDVALUES.items())
    )
    lines = []
    for i, t in enumerate(np.linspace(0.0, t_end, 201)):
        lines.append(
            f"Step {i}, Time: {t:g}, CPUs: {cpus or ntask}, MultiDomains: 8, HighestActiveTimeBin: 20\n"
        )
        lines.append("                          diff            max          cumulative\n")
        lines.append(
            f"total               {1.0:10.2f}  100.0% {1.0:6.2f} {init + rate * t:10.2f}  100.0%\n\n"
        )
    (run / "output" / "cpu.txt").write_text("".join(lines))
    return run


def table_row(out, bench_id):
    return next(line for line in out.splitlines() if line.startswith(f"| `{bench_id}` | "))


def test_efficiency_only_against_same_machine(tmp_path, capsys):
    runs = [
        make_run(tmp_path, "puma-sh03_n0047_t0000-0500_r1", 47, 2315.0, 1000.0),
        make_run(tmp_path, "puma-sh03_n0094_t0000-0500_r1", 94, 186.0, 600.0),
        make_run(tmp_path, "launch-sh03_n0096_t0000-0500_r1", 96, 50.0, 400.0),
        make_run(tmp_path, "launch-sh03_n0192_t0000-0500_r1", 192, 50.0, 250.0),
    ]
    scaling_table.main(["--campaign", "test", "--no-fig", *map(str, runs)])
    out = capsys.readouterr().out
    # The smallest point on each machine is its own reference, never the other machine's
    assert "1.00 (ref) | 1.00 (ref)" in table_row(out, "puma-sh03_n0047_t0000-0500_r1")
    assert "1.00 (ref) | 1.00 (ref)" in table_row(out, "launch-sh03_n0096_t0000-0500_r1")
    # launch n0192 vs launch n0096: E = 400*96 / (250*192) = 0.80 (vs puma n0047 it would be 0.98)
    assert "| 1.60 | 0.80 |" in table_row(out, "launch-sh03_n0192_t0000-0500_r1")
    # puma n0094 vs n0047: E = 1000*47 / (600*94) = 0.83
    assert "| 1.67 | 0.83 |" in table_row(out, "puma-sh03_n0094_t0000-0500_r1")
    assert "note:" not in out  # 0.51135 code units = 499.99 Myr counts as the name's 500


def test_reach_499_99_myr_counts_as_500(tmp_path):
    p = scaling_table.Point(
        make_run(tmp_path, "launch-sh03_n0192_t0000-0500_r1", 192, 0.0, 1.0), "param.txt"
    )
    assert p.reach_myr == 500
    assert p.wall(200.0, 500.0) is not None  # the last window must not be dropped as unreached
    assert p.wall(200.0, 1000.0) is None


def test_ntask_mismatch_raises(tmp_path):
    run = make_run(tmp_path, "launch-sh03_n0096_t0000-0500_r1", 96, 0.0, 1.0, cpus=94)
    with pytest.raises(ValueError, match=r"name says 96 tasks, cpu\.txt 94"):
        scaling_table.Point(run, "param.txt")
