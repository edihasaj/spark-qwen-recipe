# Third-party notices

The repository's original scripts, unit and documentation use the MIT license
in [LICENSE](LICENSE). Third-party runtimes and model weights are not included.
Their licenses remain separate from this repository's license.

| Component | Role | License/source |
| --- | --- | --- |
| eugr/spark-vllm-docker | Spark Docker runtime packaging and upstream recipe. | [MIT](https://github.com/eugr/spark-vllm-docker/blob/main/LICENSE). |
| local-inference-lab/vllm | vLLM serving fork used by the pinned runtime. | [Apache-2.0](https://github.com/local-inference-lab/vllm/blob/main/LICENSE). |
| vLLM | Original inference engine. | [Apache-2.0](https://github.com/vllm-project/vllm/blob/main/LICENSE). |
| nvidia/Qwen3.8-Flash-Next-FP4-Local | Selected model checkpoint. | The retained model-card evidence identifies the NVIDIA Open Model Agreement. Confirm the terms at the pinned revision before redistribution; no weights are redistributed here. |
| NVIDIA driver and nvidia-smi | Clock control and GPU measurements. | Installed NVIDIA software; not redistributed here. |

The upstream repository license identifiers were checked on 30 October 2026.
A runnable derived-image release must retain the licenses and applicable notices
for its full contents. This draft does not provide or license a derived image.

The clock-cap unit was independently authored using NVIDIA's existing
`nvidia-smi -lgc` interface. [Mia's public post](https://x.com/MiaAI_lab/status/2115804348068278780)
prompted the local experiment; no code from the post was copied, and its results
are not substituted for our own measurements.
