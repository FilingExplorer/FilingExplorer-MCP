# filingexplorer-mcp

A [Model Context Protocol](https://modelcontextprotocol.io) server for the
[FilingExplorer](https://www.filingexplorer.com) API. It gives an MCP client (Codex,
ChatGPT with a compatible connection, Claude Desktop, or Claude Code) tools for public SEC
filing data: company profiles and filing lists, reported financials, verbatim filing text,
Form 13-F institutional holdings,
Form 4 insider trades, ETF holdings, and your own watchlists.

> **0.x: tool names, parameters and outputs may change between minor versions.**

The server runs locally on your machine and calls the FilingExplorer API with your own API
token. This package exposes stdio, not a hosted HTTP endpoint.

## Choose your client

| Client | Connection | Instructions |
|---|---|---|
| Codex CLI / IDE / compatible local desktop host | Local stdio | [Codex setup](#codex) |
| ChatGPT web | Remote MCP connection required; this package alone is insufficient | [ChatGPT setup](#chatgpt) |
| Claude Desktop | Local stdio | [Desktop setup](#claude-desktop) |
| Claude Code | Local stdio | [CLI setup](#claude-code) |

## Requirements

- Python 3.10 or newer, or [uv](https://docs.astral.sh/uv/)
- A FilingExplorer API token. API keys are free: [sign up](https://www.filingexplorer.com/sign-up),
  then create a key at [filingexplorer.com/api-keys](https://www.filingexplorer.com/api-keys).
  See [filingexplorer.com/developers](https://www.filingexplorer.com/developers) for plan limits.

### Free and paid plans

A free account can create an API key and use every tool in this server. The free plan has a
small monthly request allowance (currently 100 requests a month, with short burst limits),
which is enough to try the server over a few conversations. One MCP conversation usually makes
several API calls, so heavier use needs a paid plan. A few options also need a paid plan: see
the notes under [Tools](#tools).

When the allowance runs out, tools return a rate-limit error that says when you can retry.

## Install and run

```bash
uvx filingexplorer-mcp
```

or install it into an environment and run the script:

```bash
pip install filingexplorer-mcp
filingexplorer-mcp
```

The server speaks MCP over stdio, so it is normally started by your MCP client rather than by
hand.

## Configuration

| Variable | Required | Purpose |
|---|---|---|
| `FILING_EXPLORER_API_TOKEN` | yes | Your FilingExplorer API token. |
| `FILING_EXPLORER_API_URL` | no | API base URL. Default `https://api.filingexplorer.com`. |
| `FILING_EXPLORER_TIMEOUT` | no | Request timeout in seconds. Default `60`. |

All data, including filing documents, is fetched through the FilingExplorer API. The server
makes no direct requests to sec.gov.

### Codex

Install `uv` and make it available on the host running Codex. Add this to your user-level
`~/.codex/config.toml`, merging with any existing configuration:

```toml
[mcp_servers.filingexplorer]
command = "uvx"
args = ["filingexplorer-mcp"]
env_vars = ["FILING_EXPLORER_API_TOKEN"]
```

Set `FILING_EXPLORER_API_TOKEN` in the environment that launches Codex. `env_vars` forwards
it to the server. A desktop app launched from a dock may not inherit your terminal's
environment. Alternatively, replace the `env_vars` line with this table in your private
user configuration, substituting your real token locally:

```toml
[mcp_servers.filingexplorer.env]
FILING_EXPLORER_API_TOKEN = "your-token"
```

The second option stores the token in plaintext. Keep it out of version control and chat.
Use only one token configuration method.

The equivalent CLI registration is:

```bash
codex mcp add filingexplorer --env FILING_EXPLORER_API_TOKEN=your-token -- uvx filingexplorer-mcp
```

This also stores the token in configuration and can leave it in shell history; the private
configuration method above avoids putting it in a command. An API token is used here;
`codex mcp login` is for OAuth servers and does not apply to this stdio package.

Restart your Codex session, run `codex mcp list`, and use `/mcp` in the CLI to check the
active connection. Try: **"Use FilingExplorer to look up AAPL and show its company profile."**
Expect `search` followed by `get_company_profile` with Apple's returned CIK.
Configuration appearing in the list alone does not prove an API call works.

For a source checkout, replace the command and arguments with:

```toml
command = "uv"
args = ["--directory", "/absolute/path/to/FilingExplorer-MCP", "run", "filingexplorer-mcp"]
```

Keep the token configuration from above. This tests your checkout rather than the PyPI release.
OpenAI documents shared local-host configuration and both stdio and HTTP support in its
[MCP guide](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).

### ChatGPT

**ChatGPT web cannot launch `uvx` on your computer.** This repository does not implement a
remote MCP endpoint or OAuth. The REST API URL `https://api.filingexplorer.com` is not an MCP
server URL. Local desktop hosts that share Codex configuration can use the setup above;
that does not establish a web connection.

Once a hosted FilingExplorer MCP endpoint exists, connect it as follows:

1. Open [ChatGPT Plugins](https://chatgpt.com/plugins), select **+**, then **Add custom MCP server**.
2. Enter **FilingExplorer** and a description of its SEC filing tools.
3. Enter the actual HTTPS MCP endpoint under **Connection**, including its path (typically
   `/mcp`), and configure the authentication provided by that server.
4. Review the connection warning, select **Create as a plugin**, and inspect the tools.
5. Install it, start a new conversation, select FilingExplorer with `@`, and run the profile
   prompt above. Workspace permissions can restrict creation and use.

For private testing, OpenAI also supports Secure MCP Tunnel connections to stdio servers.
A tunnel is a separate deployment step and does not satisfy public directory hosting requirements.
See OpenAI's [connection guide](https://developers.openai.com/plugins/deploy/connect-chatgpt).

After server metadata changes, refresh a custom connection and start a new conversation.

### Example prompts for any connected client

- "Use FilingExplorer to show Apple's last three annual revenue figures, with fiscal periods and units."
- "Find Microsoft's latest available 10-K and read the Risk Factors section. Cite the filing."
- "Show Berkshire Hathaway's largest reported 13F positions and the reporting quarter."

Watchlist changes require a user request. Reading filings does not require creating a watchlist.
The server supplies shared workflow instructions and tool descriptions to MCP hosts; users
do not need a separate Claude-specific prompt.

### Troubleshooting

| Symptom | Check |
|---|---|
| `uvx` not found | Install uv on the executing host, or use its absolute executable path. |
| No API token / 401 | Set the token in the client process environment or private MCP configuration, then restart. |
| 402 / 403 | Check the account's entitlement and permissions for that request. |
| 429 | Follow the retry guidance; a conversation can consume several API requests. |
| Tools listed, calls fail | Check API authentication and connectivity; discovery alone does not contact the API. |
| ChatGPT cannot connect to the API URL | Supply an MCP endpoint or configured tunnel, not the REST API base URL. |

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "filingexplorer": {
      "command": "uvx",
      "args": ["filingexplorer-mcp"],
      "env": { "FILING_EXPLORER_API_TOKEN": "your-token" }
    }
  }
}
```

### Claude Code

```bash
claude mcp add filingexplorer --env FILING_EXPLORER_API_TOKEN=your-token -- uvx filingexplorer-mcp
```

## Tools

| Area | Tool | What it returns |
|---|---|---|
| Search and company | `search` | Companies, securities and 13F filers matching a name, ticker, CIK or CUSIP. |
| | `get_company_profile` | Name, CIK, ticker, exchange, SIC industry, fiscal year end, shares outstanding. |
| | `get_company_filings` | A company's SEC filings with accession numbers, dates and form types. |
| | `get_company_calendar` | Fiscal year and quarter boundaries. |
| Financials | `get_company_financials` | Reported fundamentals and margins per fiscal year or quarter. |
| SEC documents | `list_filing_documents` | The documents inside one filing (main document, exhibits). |
| | `get_filing_document_text` | Verbatim text of one document, windowed for long documents. |
| | `list_filing_sections` | The extracted sections of a 10-K, 10-Q, 20-F, S-1 or F-1. |
| | `get_filing_section` | Verbatim text of one section, such as Item 1A Risk Factors. |
| 13F | `search_13f_managers` | Institutional managers that file Form 13-F. |
| | `get_13f_submission` | One manager's quarterly portfolio, top positions and changes. |
| | `get_security_holders` | Top institutional holders of a security, with quarter-over-quarter changes. |
| Insiders | `list_form4_filings` | Form 4 filings for a company or an insider. |
| | `get_form4_filing` | One Form 4 in full, including footnotes and Rule 10b5-1 disclosure. |
| | `get_form4_clusters` | Groups of insiders buying or selling the same stock within a short window. |
| Funds | `get_etf_holdings` | An ETF's holdings from its N-PORT filing. |
| Watchlists | `list_watchlists`, `get_watchlist` | Your watchlists and their items. |
| | `create_watchlist`, `update_watchlist`, `delete_watchlist` | Manage your watchlists. |
| | `add_watchlist_item`, `update_watchlist_item`, `delete_watchlist_item` | Manage watchlist items. |

Notes:

- **Verbatim text only.** The document and section tools return text exactly as filed.
- **ETF coverage is incomplete.** Some ETFs have no holdings data. The tool says so when that
  happens; an empty result means the data is not available, not that the fund holds nothing.
- **Watchlist tools act only on your own account.** The API scopes every list request to the
  owner of the token.
- Some requests (same-day or full-history filing lists, older 13-F history, longer
  insider-cluster windows) need a paid FilingExplorer plan. These return a clear error on
  other plans.

## Output format

Tools return compact, YAML-like text: empty fields are omitted, and lists include a hint such
as `call again with offset=50 for more` when more results exist. Long texts come in windows
of `max_chars` characters with the next `offset` stated in a header line.

Errors come back as tool errors with the HTTP status and the API's message, for example
`Not found (404): Company not found` or `Rate limited by the FilingExplorer API (429). Retry
after 30 seconds.`

## Development

```bash
uv sync
uv run ruff check .
uv run pytest -m "not live"
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the commit hooks and the publication check.

The offline suite uses hand-written fixtures and includes a real MCP stdio handshake,
tool discovery, annotations, validation errors and missing-token handling. Live tests need
`FILING_EXPLORER_API_TOKEN`. For a single read-only check through the actual stdio process:

```bash
uv run pytest tests/test_protocol.py -m live
```

The full live suite also creates, updates and deletes a temporary watchlist in the configured
account, and consumes API requests:

```bash
FILING_EXPLORER_API_TOKEN=your-token uv run pytest -m live
```

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
