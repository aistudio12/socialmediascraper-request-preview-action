# SocialMediaScraper MCP Request Preview

**Public source Action; not listed on GitHub Marketplace and no tagged release yet.**

Validate a prospective social-data request in CI before enabling any data acquisition. This composite Action talks to the real local Python MCP server using the official Python MCP SDK. It calls only `list_operations`, `describe_operation`, and `preview_request`. It does not call `execute_request`, collect social-media records, accept an API key, or send a data request.

[SocialMediaScraper](https://socialmediascraper.org/) · [Current API documentation](https://socialmediascraper.org/docs/) · [Operation catalog](https://socialmediascraper.org/apis/) · [Pricing](https://socialmediascraper.org/pricing/)

## Install the public source Action

Use the immutable public commit below. Marketplace listing is not required to reference a public Action repository. The repository CI also uses `uses: ./` to test its own checked-out source.

Requirements: Linux or macOS, Bash, and Python 3.11+. GitHub-hosted Ubuntu/Python 3.13 successfully ran the composite Action and seven actual SDK/stdio boundary tests on November 30, 2026 ([run and logs](https://github.com/aistudio12/socialmediascraper-request-preview-action/actions/runs/46398894259)). Local validation used macOS/Python 3.13. No paid data requests were made.

```yaml
permissions:
  contents: read
jobs:
  preview:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
        with:
          persist-credentials: false
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1
        with:
          python-version: '3.13'
      - id: preview
        uses: aistudio12/socialmediascraper-request-preview-action@63db034452ea562e09b6a60da3c206fc66de7c86
        with:
          operation-id: youtube_profile
          parameters-json: '{"channel_id":"UC_SYNTHETIC_EXAMPLE"}'
          idempotency-key: ci-preview-001
```

`UC_SYNTHETIC_EXAMPLE` is a synthetic identifier, not evidence of a real channel or successful data collection. The full commit reference pins the complete source that passed the linked GitHub CI run; it is not a Marketplace version tag.

## Local source installation and preview

From a checkout of this repository, the actual local installation path is:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps --no-build-isolation ./vendor
SMP_PARAMETERS_JSON='{"channel_id":"UC_SYNTHETIC_EXAMPLE"}' .venv/bin/python -I scripts/preview.py
```

The bootstrap uses this source-installation approach in a temporary environment automatically. It does not fetch an unpublished `socialmediascraper-mcp` distribution from PyPI.

## Inputs and outputs

| Input | Purpose |
| --- | --- |
| `operation-id` | Operation ID from the fixed catalog; defaults to `youtube_profile`. |
| `parameters-json` | A JSON object using exact schema keys. Duplicate keys, nonfinite numbers and credential fields are rejected. Maximum 16 KiB. |
| `idempotency-key` | Preview-only identifier, 8–128 ASCII letters, digits, `_`, `.`, `:`, `-`. No request is executed. |

| Output | Meaning |
| --- | --- |
| `report-path` | A temporary JSON file containing the operation description and request plan. The URL/body can contain your input values. It is **not automatically uploaded**. |
| `estimated-usd` | Snapshot estimate, not a current quote. A nonzero estimate does not mean the Action spent that amount. |
| `catalog-sha256` | Digest of the fixed catalog used by the client. |

Do not put API keys, tokens, passwords, personal records or other secrets in any input, even under an innocent field name. Workflow inputs themselves can be visible in GitHub run metadata. The script prints only a generic completion summary and does not echo parameters or SDK errors containing inputs. Keep any report artifact private if its input data is sensitive; this Action never uploads it for you.

## What is pinned

The unmodified adapter source comes from [commit `724ae6103d7f12b5212e3e60ad5399f2b64fd36e`](https://github.com/aistudio12/socialmediascraper-mcp/tree/724ae6103d7f12b5212e3e60ad5399f2b64fd36e). Source provenance is recorded in `source-provenance.json`; its MIT notice is retained under `vendor/LICENSE`.

The catalog contains 197 operations, label `2026-11-23.2`, SHA-256 `e58d0cbcded712fe170c92605f6f15e8758f7ba9efbd29e4ce11a0aaeaae0810`. The official MCP SDK is pinned to `mcp==2.3.0`, with fixed dependency versions in `requirements.lock`. The launcher verifies installed adapter source and catalog hashes before starting stdio.

The same version label does **not** imply byte-identical live contracts. A newer official schema observed on November 30, 2026 added optional `x-price-version` headers and broader response declarations while retaining the operation IDs. Compare the [latest official OpenAPI](https://socialmediascraper.org/openapi.json) and current prices before a separate real request. This Action does not update the catalog automatically or prove compatibility with all current fields/status codes.

## Execution and network boundary

Setup creates a temporary virtual environment, downloads fixed dependencies from public PyPI, installs the bundled fixed source and removes the environment afterwards. Those setup downloads are network access; preview tool calls remain offline.

The client launches only this Action's fixed stdio guard, with no user-controlled command. Inputs are passed through environment variables and parsed as JSON, never inserted into shell source. The child clears inherited credentials and forces `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. A Python audit hook rejects outbound socket operations. This is defense in depth for this pinned Python process, not a general OS sandbox.

The adapter exposes four tools, but the Action's hardcoded client calls only the three offline tools. The local estimate/reservation design is not an account-wide server-enforced billing cap. Live data execution belongs in a separate explicitly authorized integration with a customer-owned key and prepaid balance. This Action does not provide such an execution input.

## Validation and support

Local checks use actual SDK/stdio calls, not a fake MCP client: schema-correct `channel_id`, unsupported `channelId`, missing/empty identifiers, credential/duplicate-JSON rejection, shell-like text that must remain inert, and the network guard. The test workflow is provided under `.github/workflows/ci.yml`; the linked GitHub run passed on public Ubuntu (seven tests, plus the composite positive preview and report assertions).

To reproduce locally, create an isolated Python environment, install `requirements.lock`, then install `./vendor` with `--no-deps --no-build-isolation`, and run `python -I -m unittest discover -s tests -v`. No provider API key is needed. See `PRIVACY.md` and `SECURITY.md` for data handling and reporting. This is developer tooling, not a hosted service, crawler result, desktop-client test, or npm/PyPI publication claim.

This implementation and documentation were prepared for SocialMediaScraper with AI assistance. The Action and bundled adapter are MIT-licensed. Report issues through [this repository](https://github.com/aistudio12/socialmediascraper-request-preview-action/issues), or use the support channels on the [official website](https://socialmediascraper.org/).
