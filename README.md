# Qwen coding workers on DGX Spark

## Set up with your AI agent

Give this to your AI agent: [agent-ready.md](https://raw.githubusercontent.com/edihasaj/spark-qwen-recipe/main/agent-ready.md)

```
Set me up on spark-qwen-recipe: https://raw.githubusercontent.com/edihasaj/spark-qwen-recipe/main/agent-ready.md
```

An operations recipe for running Qwen coding workers on one or two
DGX Sparks, built on [eugr/spark-vllm-docker](https://github.com/eugr/spark-vllm-docker).
The goal is useful coding throughput with a conservative GPU clock ceiling and
observable temperatures during sustained use.

**Status: v0.1.0 public preview.** The clock-cap unit and temperature
sampler are self-contained. Reproducing the complete serving stack still needs
a public build of the qualified runtime repairs. The required image is not
published here. See [release status](docs/release-status.md).

## What this adds

- A 2,200 MHz graphics-clock ceiling configured to apply at boot, with
  verification and explicit rollback.
- A serving profile selected for coding work: ten slots per Spark, a 4,096-token
  prefill budget, MTP depth four and aligned prefix caching qualified with exact
  tool-input replay checks.
- A read-only temperature sampler that records no prompts or model output.
- The measured tradeoff between smaller prefill chunks and completed work.
- A drain-and-qualify procedure that preserves active user requests.

The 2,200 MHz value is a graphics-clock ceiling, not a temperature limit. Cooler
operation is the goal; a measured temperature reduction and longer hardware life
have not been established. Energy savings are not the objective of this recipe.

## Serving layout

```mermaid
flowchart LR
    Client["Coding clients"] --> Front["Authenticated router"]
    Front --> A["Spark A: complete model replica\n10 scheduler slots"]
    Front --> B["Spark B: complete model replica\n10 scheduler slots"]
```

Each Spark runs the same model independently. This is two replicas, not one
model split across two devices. Twenty configured slots do not promise twenty
simultaneous full-context requests: each worker shares memory and token budgets.

## Start here

```sh
git clone https://github.com/edihasaj/spark-qwen-recipe.git
cd spark-qwen-recipe
```

1. Read [the profile and upstream pins](docs/serving-profile.md).
2. Follow [the thermal setup](docs/thermal.md) to apply, inspect or revert the cap.
3. Use [the measured results](docs/results.md) when choosing a prefill budget.
4. Follow [worker qualification](docs/operations.md) before admitting a runtime.

Local checks require Python 3.10+ and `uv`:

```sh
uv run --no-project python -m unittest discover -s tests -v
```

These checks use fixtures. They do not contact a Spark, change its clocks or
start a model. Live thermal and inference comparisons remain separate work.

## Credits

[eugr](https://github.com/eugr/spark-vllm-docker) supplies the Spark runtime
packaging and model recipe. [local-inference-lab/vllm](https://github.com/local-inference-lab/vllm)
supplies the serving fork; NVIDIA supplies the selected FP4 model checkpoint.
This repository contributes the operating profile, clock-cap setup, observations
and qualification procedure. It does not claim authorship of those runtimes,
kernels or weights. See [third-party notices](THIRD_PARTY_NOTICES.md).
