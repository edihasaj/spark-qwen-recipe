---
summary: 'Measured prefill tradeoffs, observed GPU clocks and the limits of current thermal evidence.'
read_when:
  - Quoting benchmark results or selecting a prefill or thermal profile.
---

# Retained observations

These observations come from retained local qualification on 29–30 October
2026. This draft summarizes them without publishing private fleet topology or
raw operational transcripts. A sanitized independently reproducible evidence
bundle remains a release requirement.

## Clock ceiling

Before the cap, sampled graphics clocks were approximately 2,437–2,522 MHz.
After applying the 2,200 MHz ceiling, loaded clocks were 2,171–2,184 MHz. Both
workers continued serving, and applying the cap did not restart their containers.
Post-change temperature snapshots were 65–67 °C under changing traffic.

There was no matched stock-versus-capped temperature comparison. The snapshots
do not prove that the cap reduced temperature by a particular amount. There is
no measured lifespan benefit and no selected temperature guarantee. Energy
savings are not the objective of this recipe.

## Prefill budget

Two 32,339-token requests decoded while a third 48,888-token prompt arrived.
Each profile used ten slots, MTP depth four, FP8 KV, disabled prefix caching and
the same clock ceiling. Every answer was checked exactly. Worker process
identity, idle boundaries and prompt/output counter deltas established isolation.

| Budget | p95 streamed-chunk gap during interference | Batch completion |
| --- | ---: | ---: |
| 4,096 | 1.805 s | 93.91–93.96 s |
| 2,048 | 1.054 s | 100.98–101.03 s |
| 1,024 | 0.662 s | 111.74–111.93 s |

The 1,024 comparison had its own matched 4,096 baseline of 94.36–94.43 seconds
and a 1.813-second p95 chunk gap. Each comparison used two repeats. The table
uses the explicit warm-up baseline from the 2,048 comparison rather than pooling
the two baseline sets.

Smaller chunks made output smoother while delaying completed work. Both are
rejected for the selected coding-worker profile. Worker A briefly used 2,048,
then returned to its exact retained 4,096 container and saved configuration.
The other worker's attempted adoption was cancelled before its original stopped.

SSE chunks can contain multiple speculative tokens; these are client-observed
arrival gaps, not per-token GPU latency. Fixed baseline/candidate order and two
synthetic repeats do not establish complete agent-task performance.

## Unresolved worker latency

An apparently stalled group had completed 31 successful reads. Calls took
56–262 seconds with 29k–54k input tokens; observed Gateway queue waits were
1–266 milliseconds. No RAM exhaustion, preemption or thermal throttling was
observed in that investigation. Repeated uncached prefill remains a hypothesis
for the long calls. The clock cap and smaller prefill chunks have not established
a fix for coding-worker completion time.

Prefix caching remains disabled because exact cached tool-input replays failed.
An aligned-cache trial is prepared but unstarted. It is not part of the admitted
profile, and no cache-related speedup is claimed.
