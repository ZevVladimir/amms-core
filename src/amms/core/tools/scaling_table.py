"""
`amms scaling-table --campaign <name> <bench dir>...`

Builds strong-scaling comparison tables (markdown is provided to be placed in Obsidian)
Creates a plot comparison: <products>/bench_<campaign>/figures/scaling_<physics>.png

Identity = the dir *name* as a BenchID, read without resolving
E only vs the smallest-NTask point on the same machine (hardware differs across machines)
Compare machines on core-h / Gyr
Separate out the initial step (step 0) and exclude it from windows
Limtis:
    One physics token per call
    repeats (r>1) are rows, not averaged
    pass only finished runs (shared comparison stretch shrinks to the shortest run)
"""

from __future__ import annotations

import argparse
import itertools
from pathlib import Path

import numpy as np

from amms.core.analysis import scaling
from amms.core.codes import arepo
from amms.core.config.paths import products_root
from amms.core.ids import BenchID


class Point:
    def __init__(self, run: Path, param: str):
        self.bid = BenchID.parse(run.name)
        p = arepo.read_usedvalues(run / f"{param}-usedvalues")
        self.myr = arepo.Units.from_usedvalues(p).time_myr  # Myr per code time unit
        self.cpu = arepo.read_cpu_series(run / p["OutputDir"] / "cpu.txt")
        if self.cpu.ntask != self.bid.ntask:
            raise ValueError(
                f"{run.name}: name says {self.bid.ntask} tasks, cpu.txt {self.cpu.ntask}"
            )
        # Whole Myr: TimeMax 0.51135 is 499.99 Myr which the name and window edge will call 500 Myr
        self.reach_myr = round(float(self.cpu.time[-1]) * self.myr)

    def wall(self, m0: float, m1: float) -> float | None:
        """
        The wall time [s] for sim time to advance m0 -> m1 [Myr]
        None if the run didn't get that far
        """
        if m1 > self.reach_myr:
            return None
        t1 = min(m1 / self.myr, float(self.cpu.time[-1]))
        return scaling.wall_between(
            self.cpu.time, self.cpu.cumulative_s["total"], m0 / self.myr, t1
        )


def _cell(x: float | None, fmt: str) -> str:
    return "-" if x is None else fmt.format(x)


def _figure(pts, ref, edges, chg, m0, m1, out: Path, campaign: str) -> Path:
    import matplotlib.pyplot as plt

    from amms.core.plotting.provenance import savefig

    color = {m: f"C{i}" for i, m in enumerate(sorted(ref))}
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11, 4))
    for p in pts:
        y = np.array([np.nan if v is None else v for v in chg[p.bid]])
        ax0.stairs(y, edges, color=color[p.bid.machine], lw=1 + p.bid.ntask / 192, label=str(p.bid))
    ax0.set_xscale("symlog", linthresh=5)  # otherwise the 0-5Myr startup window would be a sliver
    ax0.set_xlabel("sim time [Myr]")
    ax0.set_ylabel("core-h per Gyr")
    ax0.legend(fontsize=6)

    for m, r in ref.items():
        ps = [p for p in pts if p.bid.machine == m]
        wr = r.wall(m0, m1)
        e = [scaling.efficiency(wr, r.bid.ntask, p.wall(m0, m1), p.bid.ntask) for p in ps]
        ax1.plot([p.bid.ntask for p in ps], e, "o-", color=color[m], label=m)

    ax1.axhline(1, color="0.6", ls=":")
    ax1.set_xscale("log", base=2)
    ax1.set_ylim(0, 1.1)
    ax1.set_xlabel("MPI tasks")
    ax1.set_ylabel(f"E over {m0:g}-{m1:g} Myr (vs smallest on machine)")
    ax1.legend()

    out.mkdir(parents=True, exist_ok=True)
    path = savefig(
        fig,
        out / f"scaling_{pts[0].bid.physics}.png",
        source=f"bench_{campaign}",
        repo=Path(__file__).parent,
        extra={"runs": [str(p.bid) for p in pts], "edges_myr": edges, "span_myr": [m0, m1]},
        dpi=200,
        bbox_inches="tight",
    )
    plt.close(fig)
    return path


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="amms scaling-table")
    ap.add_argument("runs", nargs="+", type=Path, help="bench dirs, named as BenchIDs")
    ap.add_argument(
        "--campaign", required=True, help="figure -> <products>/bench_<campaign>/figures/"
    )
    ap.add_argument("--edges", default="0,5,50,100,200,500", help="window edges [Myr]")
    ap.add_argument("--param", default="param.txt", help="param file the runs used")
    ap.add_argument("--no-fig", action="store_true", help="tables only")
    a = ap.parse_args(argv)

    edges = [float(x) for x in a.edges.split(",")]
    pts = sorted(
        (Point(r, a.param) for r in a.runs),
        key=lambda p: (p.bid.machine, p.bid.ntask, p.bid.repeat),
    )
    if len({p.bid.physics for p in pts}) > 1:
        raise SystemExit("one physics token per table")
    ref: dict[str, Point] = {}
    for p in pts:
        ref.setdefault(
            p.bid.machine, p
        )  # sorted, so that the smallest NTask per machine is the reference
    for p in pts:
        if p.reach_myr != p.bid.t1_myr:
            print(f"note: {p.bid} reached {p.reach_myr} Myr but its name says {p.bid.t1_myr}")
    shared = [e for e in edges[1:] if e <= min(p.reach_myr for p in pts)]
    if not shared:
        raise SystemExit("no window edge reached by every run")
    m0, m1 = edges[0], shared[-1]

    print(
        f"| bench_id | machine | tasks | reached [Myr] | init [s] | wall {m0:g}-{m1:g} Myr [h] "
        f"| S | E | core-h/Gyr {m0:g}-{m1:g} |\n|---|---|---|---|---|---|---|---|---|"
    )

    for p in pts:
        r = ref[p.bid.machine]
        w, wr = p.wall(m0, m1), r.wall(m0, m1)
        se = (
            "1.00 (ref) | 1.00 (ref)"
            if p is r
            else (f"{wr / w:.2f} | {scaling.efficiency(wr, r.bid.ntask, w, p.bid.ntask):.2f}")
        )
        ch = scaling.core_hours_per_gyr(w, p.bid.ntask, (m1 - m0) / 1e3)
        print(
            f"| `{p.bid}` | {p.bid.machine} | {p.bid.ntask} | {p.reach_myr} "
            f"| {p.cpu.cumulative_s['total'][0]:.0f} | {w / 3600:.2f} | {se} | {ch:.0f} |"
        )

    wins = list(itertools.pairwise(edges))
    head = " | ".join(f"{w0:g}-{w1:g}" for w0, w1 in wins)
    sep = "|---|" + "---|" * len(wins)
    eff, chg = {}, {}
    for p in pts:
        r = ref[p.bid.machine]
        eff[p.bid], chg[p.bid] = [], []
        for w0, w1 in wins:
            w, wr = p.wall(w0, w1), r.wall(w0, w1)
            eff[p.bid].append(
                None
                if w is None or wr is None
                else scaling.efficiency(wr, r.bid.ntask, w, p.bid.ntask)
            )
            chg[p.bid].append(
                None if w is None else scaling.core_hours_per_gyr(w, p.bid.ntask, (w1 - w0) / 1e3)
            )
    for title, table, fmt in (
        ("E vs same-machine reference", eff, "{:.2f}"),
        ("core-h per Gyr", chg, "{:.0f}"),
    ):
        print(f"\n{title}, per window [Myr]\n\n| bench_id | {head} |\n{sep}")
        for p in pts:
            print(f"| `{p.bid}` | {' | '.join(_cell(x, fmt) for x in table[p.bid])} |")

    if not a.no_fig:
        out = products_root() / f"bench_{a.campaign}" / "figures"
        print(f"\nFigure: {_figure(pts, ref, edges, chg, m0, m1, out, a.campaign)}")
