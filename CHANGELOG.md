# Changelog

## Unreleased — 1 November 2026

The local serving profile now uses aligned recurrent checkpoints for prefix
caching and reports cached prompt tokens. A retained baseline/candidate trial
preserved all 24 exact tool inputs in each profile and measured lower completed
warm-request latency at 32k and 49k inputs. The public derived runtime build
remains pending; thermal and lifespan claims are unchanged.

## 0.1.0 — 30 October 2026

This first public preview provides a 2,200 MHz GPU clock-cap systemd unit,
installation and rollback instructions, and a finite read-only temperature
sampler with seven fixture tests. It records the selected Qwen serving profile,
prefill-budget comparisons, operating contract and upstream attribution.

The complete derived runtime build, matched thermal comparison and actual
reboot-persistence verification remain pending. No hardware-lifespan extension
or measured temperature-reduction claim is made.
