# Acceptance and release evidence

## Candidate

Local verification on Windows on 2026-11-29 used candidate
`28cc287c665281077cbc00a1729d1efe4ec7134b`, Python with pytest,
`moonc v1.0.0-rc1+3c0520448`, and `moonbitlang/async@0.22.10`.
The Petstore runner also uses PowerShell 7. Both local HTTP services bind to
loopback. Package resolution can use the Mooncakes registry or a populated cache.

## Results

| Check | Evidence classification | Command and observed result |
|---|---|---|
| Generated-package baseline gate | Compile only | In the Petstore runner, `moon fmt --check`, `moon check --target native --deny-warn`, and `moon test --target native --deny-warn` all exited 0. |
| Petstore generated SDK over HTTP | Behavior verified | `pwsh -NoProfile -File demo/petstore/run_demo.ps1` passed 11 checks. The independent MoonBit consumer passed 19 assertions, and the strict server recorded 12 requests and zero wire violations. The checks covered methods, paths, query, headers, JSON bodies, typed values, 204, response enums, media mismatch, four auth modes, HTTP errors, and missing credentials. Two generations matched across 9 source files. |
| T07 CRUD and fixture | Behavior verified | `python tests/test_t07.py` passed on Windows and WSL with capture fix commit `4ad0530146d7154b8acef472c6bbaff8e0660b11`. The generated SDK exercised CRUD, optional bodies, GET query, and decode behavior through CaptureTransport. The Python fixture self-check captured all 6 HTTP requests in order and passed 23 server checks. Two generations matched across 8 source files. |
| Amap local HTTP | Behavior verified | `python -m pytest tests/test_amap_integration.py -q` passed 2 cases. The strict server verified both GET requests, paths, headers, empty bodies, and `city`, `extensions`, `output`, and query API key. The example consumer verified the success response, typed city, weather, temperature, and daily forecast fields. An empty daily forecast caused the expected failure. The key is synthetic. |
| Amap live entry point | Compile only | The Amap local test generates the SDK and runs `moon fmt --check` and `moon check --target native --deny-warn` on the same executable used by the live script. |
| Amap live HTTPS behavior | Behavior verified | On 2026-11-29, `pwsh -NoProfile -File examples/amap-weather/run.ps1 -City 440300` exited 0 on Windows against `restapi.amap.com`, using the SDK at `3674156fc77d69102cad110559733bcade4fdda1`. Both requests returned success status `1`. The generated client decoded one live record for Shenzhen and a Shenzhen forecast with at least one daily entry. Reproduction requires a valid Web Service `AMAP_KEY` and access to the Amap API. |
| Corpus | Compile only for generated specs | `python tools/corpus_metrics.py --json-out tests/_build/corpus-metrics/summary.json --report-out tests/_build/corpus-metrics/report.md` reported 6/6 generated packages compiled. Four of five real-world specs generated and compiled. The archived OAI Petstore returned `unsupported.response_status` for its `default` responses. |

The corpus boundary is documented in [SUPPORTED_OPENAPI.md](SUPPORTED_OPENAPI.md).
See [CORPUS_REPORT.md](CORPUS_REPORT.md) for the fixture-level breakdown.

`python -m pytest tests -q` passed all 118 tracked cases in 199.51 seconds on
Windows and 120.54 seconds on WSL. The original working directory also
collected 11 ignored historical tests. Earlier Windows runs encountered
intermittent native process launch failures, including `os error 5` and an
MSVC `LINK.EXE` startup failure. The clean Windows checkout passed on retry.

## Fault injection

An independent reviewer reran the Petstore baseline and mutated disposable
copies of the generated SDK. With the fixture running on loopback, each copy
was tested from its generated-package root with
`moon run integration --target native -- http://127.0.0.1:<port> demo-token demo-user demo-pass demo-api-key`.
Each mutation caused exit code 1.

| Mutation | Observed failure |
|---|---|
| Generated `get_pet_by_id` sent POST | Consumer received `SdkError.Http` 404 |
| Generated `get_pet_by_id` omitted `verbose` | Server rejected the query and consumer received `SdkError.Http` 400 |
| Generated `Pet` decoder read `wrong_name` instead of `name` | Consumer received `SdkError.Decode` for a missing required property |

## Hosted verification

Use `gh run list --workflow cross-platform-ci.yml --commit <sha>` and
`gh run view <run-id> --json headSha,conclusion,jobs` to check the published
revision. Ubuntu and Windows must both pass. The workflow runs the Petstore
wire demo, T07, the Amap loopback cases in pytest, and native compilation.
Baseline SHA `1de7e10d68739408c03cfc3fb4ae73faadb2b479` passed the previous
workflow on both platforms. [Baseline run](https://github.com/Atman-Angle/oas2moon/actions/runs/46027694209)

## Release provenance

The Mooncakes 0.1.1 umbrella and four components were published from
`4bae49e62a0699992fcfcab4511c885ec7e6ad2f`. The GitHub `v0.1.1` tag points
to the earlier snapshot `d41950a`.
