---
summary: 'Two-replica routing, graceful draining, runtime qualification and recovery boundaries.'
read_when:
  - Admitting, replacing, draining or rolling back a worker.
---

# Worker admission and recovery

The reference deployment runs two complete model replicas and two authenticated
routers. Both routers see the same workers and use a stable session key for
consistent routing. Model memory is not pooled between Sparks.

Keep worker listeners on loopback or the private interconnect and make the
authenticated router the client entry point. Keep router management endpoints
private. Never put a bearer key in command-line arguments or diagnostic output.
Tools execute in the client, not inside the inference provider.

Capacity should derive from distinct healthy, registered, unfenced workers.
Ten slots on each of two workers means twenty configured worker slots. A local
client admission limit is not a global reservation across all clients, and a
drained worker must disappear from the advertised capacity.

## Planned replacement

This is an operating contract, not an unattended updater supplied by this draft.

1. Fence the selected worker on every router and stop automatic registration
   from readmitting it. Confirm the remaining worker can serve new requests.
2. Read authenticated running and waiting gauges. Let existing work finish and
   require three consecutive idle readings. An unreadable metric is not idle.
3. Record the exact container ID, image, configuration and restart policy. Keep
   that container for rollback. Only after confirmed idle, stop gracefully with
   no finite timeout that escalates to killing user work.
4. Start an owned candidate behind the fences with an independent recovery path.
   Retain the original; fail closed on unknown ownership or configuration drift.
5. Qualify authentication, Responses, streaming terminals, typed tools, exact
   multiline arguments, structured outputs, long contexts and distinct concurrent
   sessions. For prefix caching, verify exact tool arguments after repeated warm
   requests and interleaved sessions, and require provider-reported cached tokens
   on subsequent turns. Stable routing alone does not prove cache reuse.
   Model-generated commands must never execute in these checks.
6. Readmit the candidate only after qualification and verify every router's worker
   list, drain markers and advertised capacity. For rejection, restore the exact
   original, verify health, then reopen routes.

Record qualification and the decision to admit durably before opening a route.
After a candidate may have served users, recovery must preserve that candidate
and finish admission. Replacing it with the old container requires a fresh drain;
an old automatic rollback must not stop new user work.

The retained startup procedure uses an 8 GiB available-memory guard; admission
studies also check memory floors. A public controller implementing this full
contract is not included yet. Do not infer safe automated replacement from an
HTTP health response alone.

Applying the GPU clock ceiling is independent of replacing a model container.
No replacement, router restart or client-model change is needed to apply it.
