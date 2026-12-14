import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("results.csv", newline="") as file:
    rows = [row for row in csv.DictReader(file)
            if row["file"].startswith("scaling_n")]

rows.sort(key=lambda row: int(row["ranks"]))
ranks = [int(row["ranks"]) for row in rows]
times = [float(row["loop_time_s"]) for row in rows]
speedup = [times[0] / time for time in times]
efficiency = [speed / rank for speed, rank in zip(speedup, ranks)]

fig, axes = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)

for ax, measured, ideal, label in [
    (axes[0], speedup, ranks, "Speedup"),
    (axes[1], efficiency, [1] * len(ranks), "Efficiency"),
]:
    ax.plot(ranks, measured, "o-", label="Measured")
    ax.plot(ranks, ideal, "--", label="Ideal")
    ax.set(xlabel="MPI ranks", ylabel=label, xticks=ranks)
    ax.grid(alpha=0.25)
    ax.legend()

fig.savefig("figures/task2_scaling.png", dpi=180)
