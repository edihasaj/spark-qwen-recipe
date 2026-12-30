# Agent-ready setup: Qwen coding workers on DGX Spark

Instructions for an AI agent. Do the setup; do not just explain it back. Stop and
ask the human before any `sudo` or clock-policy change, and do not start or stop
a model, router, or container.

## Decide which path

| Situation | Path |
| --- | --- |
| No DGX Spark available, or only want to check the repo | Local checks only: §1 + §3 |
| On a DGX Spark and want the 2,200 MHz graphics-clock ceiling | Local checks, then thermal setup: §1, §2, §3 |
| Want the full Qwen serving stack | Stop after §1. The complete public serving build is not published yet — see `docs/release-status.md`. Do not substitute the upstream image for the qualified runtime. |
| A clock-management service is already present on the host | Inspect first (§2). Do not overwrite a different policy already managed there. |

## 1. Clone and run the local checks

```sh
git clone https://github.com/edihasaj/spark-qwen-recipe.git
cd spark-qwen-recipe
uv run --no-project python -m unittest discover -s tests -v
```

Requires Python 3.10+ and `uv`. These checks use fixtures only: they do not
contact a Spark, change clocks, or start a model.

## 2. Thermal setup (on a DGX Spark only)

Confirm the human wants the clock cap applied, and that `/usr/bin/nvidia-smi`
exists. Inspect first:

```sh
systemctl cat spark-gpu-clock-limit.service
nvidia-smi -i 0 -q -d CLOCK
```

Only if no conflicting policy is in place, install the cap:

```sh
sudo install -m 0644 systemd/spark-gpu-clock-limit.service /etc/systemd/system/spark-gpu-clock-limit.service
sudo systemd-analyze verify /etc/systemd/system/spark-gpu-clock-limit.service
sudo systemctl daemon-reload
sudo systemctl enable --now spark-gpu-clock-limit.service
systemctl show spark-gpu-clock-limit.service -p Result -p ExecMainStatus -p ActiveState
```

Take one read-only temperature snapshot:

```sh
uv run --no-project python scripts/thermal_snapshot.py
```

To revert, confirm with the human first (disabling alone leaves the cap applied):

```sh
sudo systemctl disable --now spark-gpu-clock-limit.service
sudo nvidia-smi -i 0 -rgc
```

## 3. Verify

- The unit test command in §1 exits 0.
- If the cap was applied: the `systemctl show` output reports
  `ActiveState=active` and `Result=success`.
- If the cap was applied: `uv run --no-project python scripts/thermal_snapshot.py`
  prints a JSON snapshot. If it fails, report the failure; do not retry with
  different flags.

## Read next

- [Serving profile](https://github.com/edihasaj/spark-qwen-recipe/blob/main/docs/serving-profile.md)
- [Thermal setup](https://github.com/edihasaj/spark-qwen-recipe/blob/main/docs/thermal.md)
- [Release status](https://github.com/edihasaj/spark-qwen-recipe/blob/main/docs/release-status.md)
- [Worker qualification](https://github.com/edihasaj/spark-qwen-recipe/blob/main/docs/operations.md)
- [Measured results](https://github.com/edihasaj/spark-qwen-recipe/blob/main/docs/results.md)
