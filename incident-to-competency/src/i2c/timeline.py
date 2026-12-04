"""Step 5 (optional): rebuild what really happened from furnace process data.

Reads a 1-second process log (as exported from Level-1/Level-2 automation)
and finds the classic delayed-ignition pattern:

  ignition command  ->  gas flowing, no flame  ->  pressure spike

It also checks whether a purge happened before each ignition attempt.
Column names expected (rename yours to match):
  time, ignition_cmd (0/1), gas_flow_nm3h, air_flow_nm3h, flame_detected (0/1), furnace_pressure_pa
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class Event:
    time: pd.Timestamp
    kind: str
    detail: str


def synthetic_log(seed: int = 7, start: str = "2026-01-15 10:00:00") -> pd.DataFrame:
    """A made-up 6-minute log reproducing a delayed ignition. For demos only."""
    rng = np.random.default_rng(seed)
    n = 360
    t = pd.date_range(start, periods=n, freq="s")
    ign = np.zeros(n, int); gas = np.zeros(n); air = np.full(n, 800.0)
    flame = np.zeros(n, int); p = rng.normal(5, 1.5, n)
    # attempt 1 at 60 s, gas on 60-85 s, no flame
    ign[60:63] = 1; gas[60:86] = 140
    # attempt 2 at 120 s without purge (air low in between), gas on 120-190 s
    air[86:120] = 250
    ign[120:123] = 1; gas[120:191] = 150
    # delayed ignition at 191 s -> pressure spike, flame detected after
    p[191:196] = [180, 260, 140, 60, 20]
    flame[191:] = 1; gas[191:] = 120
    return pd.DataFrame({"time": t, "ignition_cmd": ign, "gas_flow_nm3h": gas, "air_flow_nm3h": air,
                         "flame_detected": flame, "furnace_pressure_pa": p.round(1)})


def analyse(df: pd.DataFrame, spike_pa: float = 80, purge_air: float = 600, purge_s: int = 20) -> tuple[list[Event], dict]:
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"])
    dt = df["time"].diff().dt.total_seconds().fillna(1).clip(upper=5)
    unburnt = (df["gas_flow_nm3h"] > 0) & (df["flame_detected"] == 0)
    df["unburnt_nm3"] = (df["gas_flow_nm3h"] / 3600 * dt).where(unburnt, 0).cumsum()
    events: list[Event] = []
    starts = df.index[(df["ignition_cmd"].diff() == 1) | ((df.index == 0) & (df["ignition_cmd"] == 1))]
    for i in starts:
        win = df.loc[max(0, i - purge_s): i - 1]
        purged = len(win) >= purge_s and (win["air_flow_nm3h"] >= purge_air).all() and (win["gas_flow_nm3h"] == 0).all()
        lit = df.loc[i: i + 10, "flame_detected"].max() == 1
        events.append(Event(df.at[i, "time"], "ignition_attempt",
                            f"{'flame proven' if lit else 'NO FLAME within 10 s'}; purge before attempt: {'yes' if purged else 'NO'}"))
    for i in df.index[(df["furnace_pressure_pa"] > spike_pa) & (df["furnace_pressure_pa"].shift(1) <= spike_pa)]:
        events.append(Event(df.at[i, "time"], "pressure_spike",
                            f"{df.at[i, 'furnace_pressure_pa']:.0f} Pa; unburnt gas fed before this point ~{df.at[i, 'unburnt_nm3']:.2f} Nm3"))
    runs = (unburnt != unburnt.shift()).cumsum()
    longest = int(unburnt.groupby(runs).sum().max()) if unburnt.any() else 0
    summary = {
        "ignition_attempts": len(starts),
        "failed_attempts": sum("NO FLAME" in e.detail for e in events if e.kind == "ignition_attempt"),
        "attempts_without_purge": sum("purge before attempt: NO" in e.detail for e in events if e.kind == "ignition_attempt"),
        "longest_gas_without_flame_s": longest,
        "total_unburnt_gas_nm3": round(float(df["unburnt_nm3"].iloc[-1]), 2),
        "pressure_spikes": sum(e.kind == "pressure_spike" for e in events),
        "peak_pressure_pa": float(df["furnace_pressure_pa"].max()),
    }
    return sorted(events, key=lambda e: e.time), summary


def plot(df: pd.DataFrame, events: list[Event], path: str | Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = df.copy(); df["time"] = pd.to_datetime(df["time"])
    fig, ax = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
    ax[0].plot(df["time"], df["gas_flow_nm3h"], color="#b5651d", lw=1.4, label="Gas flow")
    ax[0].plot(df["time"], df["air_flow_nm3h"] / 5, color="#5b8db8", lw=1, label="Air flow / 5")
    ax[0].set_ylabel("Nm3/h"); ax[0].legend(loc="upper left", frameon=False, fontsize=8)
    ax[1].fill_between(df["time"], df["flame_detected"], step="post", color="#e8a33d", alpha=.6)
    ax[1].step(df["time"], df["ignition_cmd"] * .5, where="post", color="#333", lw=1)
    ax[1].set_ylabel("Flame / ign."); ax[1].set_yticks([])
    ax[2].plot(df["time"], df["furnace_pressure_pa"], color="#a33", lw=1.2)
    ax[2].set_ylabel("Pressure, Pa")
    for e in events:
        for a in ax:
            a.axvline(e.time, color="#a33" if e.kind == "pressure_spike" else "#999", ls=":", lw=1)
    import matplotlib.dates as mdates
    ax[2].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Light-up sequence rebuilt from furnace data", fontsize=11, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
