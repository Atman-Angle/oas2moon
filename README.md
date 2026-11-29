# oas2moon

OpenAPI 3.0.x JSON/YAML → a typed MoonBit HTTP client SDK.

`oas2moon` accepts a supported OpenAPI document and emits a self-contained MoonBit package: models, typed async operations, configuration, encoding, and the runtime transport adapter. The measured corpus contains an official archived Petstore 3.0 sample, the project Petstore fixture, and curated GitHub/OpenAI/JSONPlaceholder subsets; it is not a claim of whole-spec OpenAPI compatibility.

## Architecture and authority

```mermaid
flowchart LR
  A[OpenAPI JSON/YAML] --> B[Parser / Frontend Adapter]
  B --> C[Canonical Client IR]
  C --> D[MoonBit Codegen]
  D --> E[Generated MoonBit SDK]
  E --> F[Runtime Transport Adapter]
  F --> G[HTTP API]
```

The parser AST/Frontend Model records input facts; it is **not** a Codegen input. Canonical Client IR is the sole authority consumed by Codegen. HTTP behaviour is concentrated in the generated runtime transport adapter, rather than scattered through operations.

Production semantics are MoonBit-first:

| Layer | Implementation | Responsibility |
|---|---|---|
| Frontend adapter | `src/frontend_adapter/` (MoonBit) | Parse supported JSON/YAML and form project-owned input facts |
| Validation, naming, type mapping, Canonical Client IR | `src/core_moonbit/` (MoonBit) | Generator authority |
| Codegen | `src/codegen_moonbit/` (MoonBit) | Emit the SDK from IR only |
| Runtime transport | `src/runtime_moonbit/` (MoonBit) | Requests, auth, response/error handling, real HTTP |
| CLI and test support | Python / PowerShell | Orchestrate stages, fixture server, test harness and demo support only |

Python does not parse OpenAPI, decide names/types, construct IR, or emit SDK source. The architecture table above is the public boundary.

## Installation

The CLI is installed from source. The complete MoonBit suite is available through the umbrella package:

- [Atman-Angle/oas2moon](https://mooncakes.io/docs/Atman-Angle/oas2moon)

Implementation modules are also published independently:

- [Atman-Angle/oas2moon_runtime](https://mooncakes.io/docs/Atman-Angle/oas2moon_runtime)
- [Atman-Angle/oas2moon_core](https://mooncakes.io/docs/Atman-Angle/oas2moon_core)
- [Atman-Angle/oas2moon_codegen](https://mooncakes.io/docs/Atman-Angle/oas2moon_codegen)
- [Atman-Angle/oas2moon_frontend](https://mooncakes.io/docs/Atman-Angle/oas2moon_frontend)

Prerequisites: Python 3.12+, MoonBit (`moon` on `PATH`), PowerShell 7 for the demo, and a native C toolchain (MSVC on Windows; `cc` on Ubuntu). The CLI uses only the Python standard library.

```pwsh
git clone https://github.com/Atman-Angle/oas2moon.git
Set-Location oas2moon
python --version
moon version
```

## Quick start

```pwsh
python oas2moon.py generate fixtures/petstore/openapi.json `
  --module oas2moon/petstore_demo --out ./generated/petstore `
  --ir-out ./generated/canonical.json

Push-Location ./generated/petstore
moon fmt --check
moon check --target native --deny-warn
Pop-Location
```

The quick start verifies generation, formatting, and compilation. Run the
Petstore demo to execute the generated-package tests and real HTTP checks.

The generated `client.mbt` exposes typed async operation calls; required parameters are positional and optional parameters are labelled. To execute the same package against a strict real loopback HTTP server, run:

```pwsh
pwsh -NoProfile -File demo/petstore/run_demo.ps1
```

The demo runs the product CLI, adds test-only CaptureTransport tests, runs `moon fmt`, `moon check`, and `moon test`, then has a generated MoonBit client perform CRUD, response-enum, media-mismatch, authentication, and error-path calls to the local fixture server. It also compares two fresh SDK trees byte-for-byte. See [`demo/petstore/README.md`](demo/petstore/README.md) for artifacts and manual stages.

The CLI accepts `generate INPUT --module MODULE --out DIRECTORY` and the optional
`--ir-out FILE` flag. Its exit codes are `0` for success, `1` for a missing or
unsupported input file, `2` for an invalid module name, `3` for a frontend parse
or OpenAPI version error, `4` for a deterministic unsupported-feature
diagnostic, `5` for an IR/codegen/runtime pipeline failure, and `6` when the
output path is an existing file. Generation owns the files in the output
directory and removes stale generated files before writing a new package.

Generated clients expose `Client::new` with optional base URL, Bearer, Basic,
and API-key credentials. Operations raise `SdkError`, whose variants preserve
transport, HTTP status, decode, unsupported-media-type, and authentication
failures. The runtime package defines the transport-neutral `Request` and
`Response` boundary plus `CaptureTransport` for generated-package tests.

## Verification

| Claim | Executable evidence |
|---|---|
| Generated package format, native compilation and test execution | Petstore demo steps 3–5 provide the baseline gate |
| Petstore HTTP behavior | An independent generated SDK consumer and a strict loopback server check requests, typed responses, 204, response enums, media mismatch, four auth modes, and structured errors |
| Amap HTTP behavior with a local service | The example consumer checks typed live weather and daily forecasts. The server validates both GET requests and query authentication |
| Amap HTTPS smoke test | The example supports a user-provided Web Service Key. The acceptance report records whether the live call was verified |
| Deterministic output | The Petstore demo compares source hashes. `tests/test_t13_determinism.py` covers the broader fixtures |
| Bounded corpus compilation | Four of five real-world specs compile. The official OAI sample is rejected for unsupported `default` responses |

The workflow runs on Ubuntu and Windows. Candidate SHAs, classified results,
and the fault-injection findings are recorded in the [acceptance report](docs/ACCEPTANCE.md).

## Testing and verification

Run the complete local verification from the repository root:

```pwsh
python -m pytest tests -q
python tests/test_t07.py
pwsh -NoProfile -File demo/petstore/run_demo.ps1
```

The Petstore demo is the primary wire-level acceptance check. The Python suite
includes the key-free Amap loopback test. The live smoke test settings are in
the [Amap example](examples/amap-weather/README.md).

## Supported profile and limits

The tested profile includes OpenAPI 3.0.0–3.0.3 JSON/common YAML, local refs, common models, GET/POST/PUT/PATCH/DELETE, JSON bodies/responses, common path/query/header serialization, and Bearer/Basic/API-key auth.

V1 does not support OpenAPI 3.1, external/network `$ref`, `oneOf`, `anyOf`, `discriminator`, multipart, XML, callbacks/webhooks, OAuth authorization flows, or arbitrary parameter serialization styles. Unsupported semantics must produce a stable diagnostic; a `Json` fallback is permitted only where documented wire behaviour stays correct.

Known limits: the corpus is deliberately bounded to one full archived OAI Petstore sample plus project/curated subsets, so it does not establish full GitHub/OpenAI support or arbitrary-document compatibility. A response that declares JSON but arrives with a non-JSON media type now fails explicitly as `SdkError.Unsupported`.

## Release material

- [Third-party notices](THIRD_PARTY_NOTICES.md)
- [Change log](CHANGELOG.md)
- [Quality and acceptance evidence](docs/ACCEPTANCE.md)

The current public release is `0.1.1`. The Mooncakes umbrella package and its four
implementation packages are published under the `Atman-Angle` namespace. The
release is intentionally a bounded V1: the supported profile and its limits are
documented above and in [SUPPORTED_OPENAPI.md](docs/SUPPORTED_OPENAPI.md).

## License

Distributed under the [MIT License](LICENSE).
