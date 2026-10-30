---
summary: 'Pinned upstream inputs, selected serving settings and the unpublished runtime-build dependency.'
read_when:
  - Reproducing the worker profile or updating its runtime or model revision.
---

# Serving profile

The machine-readable [profile](../profiles/qwen-workhorse.json) records the
selected inputs. The model revision and upstream base-image digest are pinned.
The qualified derived image is deliberately unset: the deployed workers include
repairs beyond the upstream base, and their complete public build is pending.

| Setting | Selected value | Reason or limit |
| --- | --- | --- |
| Replicas | One complete model per Spark. | Two independent workers can share requests; this is not tensor parallelism between hosts. |
| Scheduler slots | 10 per Spark. | Selected by a retained 8/10/12-slot comparison; this is a configured limit, not a guarantee of equal per-session speed. |
| Context limit | 262,144 tokens. | Client limits must agree. Admission checks around 95k tokens do not establish every workload at the maximum. |
| Prefill budget | 4,096 tokens. | Smaller chunks delayed completed work in the measured comparison. |
| Prefix caching | Disabled. | Repeated cached named-tool calls changed exact multiline input. |
| Speculation | MTP, depth 4. | Kept fixed during the prefill comparison. |
| KV cache | FP8. | Kept fixed during the retained qualification. |
| Kernel preparation | `B12X_AUTOTUNE_EFFORT=off`. | Uses heuristic preparation; a controlled comparison with full tuning remains unmeasured. |
| Allocator | `per_process_memory_fraction:0.8`. | Adopted from the upstream allocator repair; startup still requires a memory guard. |
| Graphics clock ceiling | 2,200 MHz. | A selected thermal operating setting, not a temperature or lifespan guarantee. |

The upstream reference is eugr's
[8ce8c5a commit](https://github.com/eugr/spark-vllm-docker/commit/8ce8c5a38a809364a40ce1e812101234b7b1be33)
and `qwen3.8-flash-next-nvfp4-solo.yaml` recipe. The base runtime is
`eugr/spark-vllm-b12x@sha256:57c24fc397c66d4d28a7d0d5f1d792934fd01a70f4574cff6315fb7bc329d5cb`.
It supplies the runtime baseline rather than all the deployed repairs.

The deployed stack also carries tool-parser, terminal-stream and structured-output
repairs and an authenticated capacity endpoint. A local image ID from one operator's
machine is not a downloadable build. Before release, these changes need a source-pinned
public build, tests and clean-machine qualification. This draft does not substitute
the upstream image for that qualified runtime.

Aligned prefix caching remains an untested deployment candidate. Keep it outside
the selected profile until exact input integrity, real cache reuse and completed
tool-loop timing pass independent qualification.
