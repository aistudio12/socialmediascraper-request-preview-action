# SocialMediaScraper MCP

Connect coding agents to public social-media research. Discover **197 documented API operations**, inspect exact parameters, and preview a request before retrieving paid data. Add **20 research Skills** for creator discovery, competitor analysis, comments, transcripts, campaign reports and evidence-backed content planning.

This repository contains a working **Python stdio MCP server** adapting the [SocialMediaScraper REST API](https://socialmediascraper.org/). It is separate from the hosted MCP service. Discovery and previews need no API key; optional live requests use your customer key and prepaid balance.

## Start with an offline preview

Requires Python 3.11+. The package is not published on PyPI; this source installation pins the runtime revision verified for these docs:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "git+https://github.com/aistudio12/socialmediascraper-mcp@0153137aaf8aec4643e99eba77934819e8bd2f6c"
```

Configure a compatible MCP client using your absolute executable path:

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "/absolute/path/to/.venv/bin/socialmediascraper-mcp",
      "env": {
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0"
      }
    }
  }
}
```

Windows uses `.venv/Scripts/socialmediascraper-mcp.exe`. See [installation and connection checks](docs/getting-started.md) for a reproducible MCP-client example. Client configuration locations vary; these examples do not claim every desktop UI was tested.

Try this prompt:

> Find the YouTube profile operation, explain its accepted identifiers, and preview channel_id UC_example_channel with idempotency_key first-youtube-preview-001. Show the URL and snapshot estimate. Do not execute a data request.

The agent should call `list_operations`, `describe_operation` and `preview_request`. No account or paid data request is needed for that first experience.

## Four tools

| Tool | Developer task | Network/cost |
| --- | --- | --- |
| `list_operations` | Search and paginate the operation catalog | Offline |
| `describe_operation` | Inspect inputs, response notes and snapshot prices | Offline |
| `preview_request` | Validate one request and inspect its plan | Offline |
| `execute_request` | Send one explicitly approved request | Paid; disabled by default |

Read the [complete tool arguments](docs/tools.md), [authentication and billing](docs/authentication-and-billing.md), and [troubleshooting](docs/troubleshooting.md). Operation-specific fields matter: the adapter does not pretend one profile or comments schema works everywhere.

## Choose a research workflow

| Goal | Guide |
| --- | --- |
| Build a sourced creator shortlist | [Creator discovery](docs/skills/social-media-creator-discovery.md) |
| Compare competitors' public content | [Competitor research](docs/skills/social-media-competitor-research.md) |
| Organize recurring audience questions | [Comment research](docs/skills/social-media-comment-research.md) and [FAQ research](docs/skills/social-media-faq-research.md) |
| Prepare source-backed video summaries or retrieval inputs | [Transcript research](docs/skills/social-media-transcript-research.md) |
| Compare a defined campaign cohort | [Campaign reports](docs/skills/social-media-campaign-report.md) |
| Develop an original brief from public evidence | [Content briefs](docs/skills/social-media-content-brief.md) |

[All 20 Skills](docs/skills/index.md) have individual guides. Install the original MIT instruction collection:

```sh
npx skills add aistudio12/socialmediascraper-skills
```

Or choose one:

```sh
npx skills add aistudio12/socialmediascraper-skills --skill social-media-campaign-report
```

Installing instructions does not fetch data, create a recurring monitor or make a paid request. Each workflow separates its inputs, research output, evidence and limitations.

## Explore all 197 operations

[The operation reference](docs/operations/index.md) provides methods, routes, exact input schemas, parameter constraints, required alternatives, snapshot prices, pagination notes, declared errors and **validated offline request plans**.

Examples: [TikTok profiles](docs/operations/tiktok_profile.md), [YouTube profiles](docs/operations/youtube_profile.md), [Instagram profiles](docs/operations/instagram_profile.md), and [Reddit comment POST requests](docs/operations/reddit_post_comments_post.md).

The live OpenAPI was read on November 30, 2026. Its operation definitions match the bundled 197-operation snapshot, version `2026-11-23.2`; only its top-level title and description differ. The [official catalog](https://socialmediascraper.org/apis/) and [current pricing](https://socialmediascraper.org/pricing/) should be checked before paid execution.

## Local, hosted or REST?

| Integration | Transport/authentication | Best starting point |
| --- | --- | --- |
| This adapter | Local stdio; no key for offline tools, local customer key for execution | [Local setup](docs/getting-started.md) |
| Hosted MCP | Streamable HTTP with documented OAuth or an existing bearer key | [Hosted MCP guide](docs/hosted-mcp.md) |
| Direct REST | HTTPS with `x-api-key` and `Idempotency-Key` | [Official API docs](https://socialmediascraper.org/docs/) |

Hosted tool names and spending controls differ from this adapter. The [native Node implementation](https://github.com/aistudio12/socialmediascraper-mcp-node) is also available as a GitHub development release; it is not published on npm.

## Move from preview to real data

Create and manage a customer key on the [website](https://socialmediascraper.org/), read [the API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/), then follow [explicit execution](docs/authentication-and-billing.md). Keep keys in your secret environment, not a prompt, repository or URL.

The local process budget reserves snapshot estimates, resets on restart, and is not shared across processes. It is not an account-level or server-enforced billing cap. Requests are single-shot, with no automatic retry, redirects or pagination. A timeout does not prove a request was free.

## Verification

The Python 0.1.1 runtime passed **18 tests**, including actual stdio MCP transport, offline tools, strict parameter validation, required-alternative handling, opt-in checks, duplicate protection and mocked HTTP execution. Documentation generation validated **197/197 offline request plans**, with network opening prohibited. These checks made no paid data query and do not certify live data accuracy, all client interfaces or billing.

[Source and verification details](docs/verification.md) state the revisions and limits. The optional [Agent Plugins manifests](plugin.json) have their own pinned runtime revision; do not assume they track documentation changes.

## License

MIT for this client and the original Skill instructions. Commercial API data access is governed separately by the [service terms](https://socialmediascraper.org/terms/) and [privacy policy](https://socialmediascraper.org/privacy/). See [LICENSE](LICENSE).
