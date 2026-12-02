# PreSales Copilot

[![tests](https://github.com/carleclan/PreSales/actions/workflows/tests.yml/badge.svg)](https://github.com/carleclan/PreSales/actions/workflows/tests.yml)

**Turn a discovery call into a qualified deal in under a minute.**

PreSales Copilot reads a customer call transcript and produces what a solutions engineer would otherwise spend an hour writing up:

- a **MEDDPICC scorecard** with verbatim evidence, gaps and the next question for each element
- a **deterministic deal health score** that flags critical gaps (no Economic Buyer, no Champion, no Pain)
- **risks, next steps and stakeholder sentiment**
- a **customer follow-up email** draft and a **CRM note**

It runs as a **CLI** or as an **MCP server**, so Claude Desktop or Claude Code can work with your deals directly ("prep me for the next Hartwell call", "what's the weakest part of this deal?").

> The idea is that the copilot does the write-up admin, which leaves the engineer more time for the customer. It drafts and scores. A human still checks and sends.

See a full example: [`examples/hartwell-discovery-analysis.md`](examples/hartwell-discovery-analysis.md)

---

## How it works

```mermaid
flowchart LR
    T[Call transcript] --> A[Analyser]
    B[Account brief] --> A
    A -- forced tool call --> C[(Claude)]
    C -- JSON matching schema --> V[Pydantic validation]
    V --> S[Scorecard + email + CRM note]
    S --> D[(Deal store)]
    D --> H[Deal health score]
    D --> M[MCP server]
    M --> CD[Claude Desktop / Claude Code]
```

Design decisions worth calling out:

| Decision | Why |
| --- | --- |
| **Forced tool call with a Pydantic schema** | The model must return structured, validated JSON. No parsing prose, no missing fields. Invalid output fails loudly. |
| **Evidence must be verbatim quotes** | Keeps the scorecard honest and auditable. A manager can check every score against what the customer actually said. |
| **Health score is deterministic, not AI** | Repeatable and explainable in a forecast call. Same inputs, same score. |
| **Scores only ratchet up across calls** | A later call that doesn't revisit an element shouldn't wipe out what an earlier call established. |
| **Read-only MCP tools need no API key** | Claude Desktop can browse deals, transcripts and health using its own model. Only `analyse_call` makes a separate API call, so the saved scorecards stay consistent. |
| **File-based deal store** | Transparent and diff-able for a demo. Swapping in Salesforce or HubSpot only touches `deals.py`. |

## Quick start

```bash
git clone https://github.com/carleclan/PreSales.git
cd PreSales
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # add your ANTHROPIC_API_KEY, then: export $(cat .env)
```

### CLI

```bash
presales-copilot deals
presales-copilot show hartwell-freight
presales-copilot analyse hartwell-freight 2026-11-18-discovery.md          # print the analysis
presales-copilot analyse hartwell-freight 2026-11-18-discovery.md --save   # and update the deal scorecard
presales-copilot analyse-file my-call.md --context my-brief.md --json      # any transcript
```

### MCP server (Claude Desktop)

Add this to `claude_desktop_config.json`, then restart Claude Desktop:

```json
{
  "mcpServers": {
    "presales-copilot": {
      "command": "/path/to/PreSales/.venv/bin/presales-copilot-mcp",
      "env": {
        "ANTHROPIC_API_KEY": "sk-ant-...",
        "PRESALES_DEALS_DIR": "/path/to/PreSales/deals"
      }
    }
  }
}
```

For Claude Code: `claude mcp add presales-copilot -- /path/to/PreSales/.venv/bin/presales-copilot-mcp`

| Tool | What it does | API key? |
| --- | --- | --- |
| `list_deals` | All deals with stage and health | No |
| `get_deal` | Deal details, scorecard and account brief | No |
| `deal_health` | Health %, critical gaps, where to focus | No |
| `list_calls` / `read_call` | Browse stored transcripts | No |
| `analyse_call` | Full analysis; optionally saves to the deal | Yes |
| `discovery_prep` (prompt) | Builds a call-prep prompt from the brief and gaps | No |

Try asking Claude: *"Analyse the Hartwell discovery call, then tell me the three things I must learn on the next call and draft the questions."*

## The sample deal

`deals/hartwell-freight/` is a **fictional** UK logistics company facing a storage end of support date, a failed DR test and contract renewals that depend on resilience. It includes an account brief and a 42-minute mock discovery call. All names and figures are invented.

Add your own deals by copying the folder structure:

```
deals/<deal-id>/
    deal.json        # account, opportunity, stage, value, target close
    brief.md         # account context
    calls/*.md       # transcripts
    analyses/*.json  # created by --save
```

## Tests

```bash
pytest
```

The suite runs offline with a fake model client. It covers schema validation, forced tool use, gap-filling for missing MEDDPICC elements, health scoring, path-traversal protection in the deal store, and the CLI.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | (required for analysis) | Claude API key |
| `PRESALES_COPILOT_MODEL` | `claude-sonnet-5-5` | Model used for analysis |
| `PRESALES_DEALS_DIR` | `./deals` | Where deals live |

## Roadmap

- CRM connectors (HubSpot, Salesforce) behind the same `DealStore` interface
- Transcript ingestion from Gong, Teams or Zoom exports
- Multi-call trend view: how qualification moved across the sales cycle
- TCO / ROI model generator from the discovery data

## About

Built by [Scott Carle](https://github.com/carleclan), an enterprise presales engineer with 20+ years in solutions engineering (most recently at Dell Technologies). This project combines a presales workflow I've run for two decades with the AI tooling I now build.

MIT licensed.
