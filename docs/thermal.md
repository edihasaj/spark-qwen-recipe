---
summary: 'Apply, observe and revert the 2200 MHz graphics-clock ceiling without claiming a measured lifespan effect.'
read_when:
  - Setting or resetting GPU clocks, collecting temperatures or assessing thermal claims.
---

# Cooler operation during sustained work

This profile limits GPU graphics clocks to 2,200 MHz. The intent is to avoid
unnecessary heat during long coding sessions. It does not set a temperature
target, adjust fan behavior or establish an extension to hardware life.
Keep the Spark's vents clear and use its supported placement and ventilation.
An external case feeling warm does not by itself measure GPU temperature.

## Apply on a Spark

The commands below change only GPU clock policy. They do not stop inference or
restart a container. First inspect an existing clock-management service; do not
overwrite a different policy already managed on that host.

```sh
systemctl cat spark-gpu-clock-limit.service
nvidia-smi -i 0 -q -d CLOCK
```

For a new installation on a compatible Spark with `/usr/bin/nvidia-smi`:

```sh
sudo install -m 0644 systemd/spark-gpu-clock-limit.service /etc/systemd/system/spark-gpu-clock-limit.service
sudo systemd-analyze verify /etc/systemd/system/spark-gpu-clock-limit.service
sudo systemctl daemon-reload
sudo systemctl enable --now spark-gpu-clock-limit.service
systemctl show spark-gpu-clock-limit.service -p Result -p ExecMainStatus -p ActiveState
```

The service runs once, retries a failed application every ten seconds, and
remains `active (exited)` on success. The driver may choose a supported clock
below the requested ceiling; observed loaded clocks were 2,171–2,184 MHz.
Boot persistence is configured, but this experiment has not verified it through
an actual reboot. A driver reset can clear the cap within the same boot.

## Observe temperatures

From the recipe checkout on the Spark, collect one snapshot or a finite series:

```sh
uv run --no-project python scripts/thermal_snapshot.py
mkdir -p measurements
uv run --no-project python scripts/thermal_snapshot.py --samples 120 --interval 5 > measurements/capped.jsonl
```

The sampler only queries `nvidia-smi`. It does not change clocks, start inference
or collect prompts, model output, hostnames or GPU serial numbers. Unsupported
numeric fields are `null`. Power is included as contextual telemetry; thermal
behavior and completed work are the evaluation targets.

A useful comparison records ambient temperature, workload, concurrency,
duration, GPU-temperature median/p95/maximum, observed clocks and completed-work
latency. Use the same model, prompt lengths and cooling arrangement. Include a
sustained steady-state interval instead of comparing isolated snapshots. Record
thermal-throttling indicators separately using the driver's supported diagnostics.
Do not infer throttling solely from clocks below the cap.

There is no selected universal temperature threshold in this recipe. Use NVIDIA's
limits for the hardware and the actual ambient conditions. No automatic clock
adjuster or thermal controller is included.

## Reapply or explicitly revert

To reapply after a driver reset:

```sh
sudo systemctl restart spark-gpu-clock-limit.service
```

To remove the cap and return clock management to the driver:

```sh
sudo systemctl disable --now spark-gpu-clock-limit.service
sudo nvidia-smi -i 0 -rgc
```

Stopping or disabling the service alone leaves the current cap applied. Resetting
clocks is a separate, intentional policy change. Neither operation promises a
particular temperature, and the recipe contains no scheduled reboot.
