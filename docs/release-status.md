---
summary: 'Public-release blockers and the boundary between the standalone thermal setup and the complete serving recipe.'
read_when:
  - Publishing the repository, shipping runtime artifacts or announcing results.
---

# Release status

Version 0.1.0 is the first public preview of this operations recipe. It includes
the thermal setup and sampler, documented serving settings and retained
observations. It does not include a derived runtime image or an automated
installation of the complete serving stack.

The self-contained portion is the clock-cap unit, its setup/rollback instructions
and the read-only sampler. The serving profile records a working local setup but
is not yet a complete clean-machine installation.

Before announcing the complete recipe:

- Provide a public source-pinned build of the exact parser, terminal-stream and
  structured-output repairs. Remove dependence on another operator's local images.
  Carry required upstream licenses and notices into that build.
- Publish sanitized benchmark programs and compact receipts sufficient to
  reconstruct the quoted results. Preserve integrity and isolation checks.
- Qualify the public build on a Spark with authenticated native APIs, exact tool
  arguments, terminal streams, structured outputs and long/concurrent workloads.
- Measure a matched sustained workload at stock and capped clocks. Report GPU
  temperatures and completed-work latency; make no lifespan claim from that test.
- Verify boot persistence during an authorized maintenance window. An enabled unit
  is not evidence that the setting survived an actual reboot.

Publishing this recipe does not deploy a worker or change a running Spark.
Runtime qualification and reboot checks require a separate maintenance window.
