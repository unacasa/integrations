# The unacasa MCP server in your assistant

Endpoint: `https://mcp.unacasa.es/mcp` (streamable HTTP, JSON-RPC 2.0, MCP server version 1.2.0). Sign-in is optional: OAuth 2.1 with dynamic client registration, metadata at `https://mcp.unacasa.es/.well-known/oauth-protected-resource`. Without sign-in the assistant has 20 calls a day; with a free unacasa account 100; paid plans no daily limit.

Tools: `find_parcel`, `check_ref`, `find_place`, `get_parcel_facts`, `get_unit_facts`, `get_place_facts`, `get_valuation` (needs the scope `unacasa.valuation`), `get_climate`, `get_soil`, `list_fields`, `search_fields`, `search`. Each answer starts with `cite_as`, the citation line, and names the source of each field.

| Client | How |
|---|---|
| Claude (web, desktop, mobile) | Settings → Connectors → Add custom connector → URL `https://mcp.unacasa.es/mcp`. The connector is also submitted to the Claude connectors directory; when listed, add it from there. Sign in from the connector to use your account quota. |
| Claude Code | the plugin: `claude plugin marketplace add unacasa/integrations`, then `claude plugin install unacasa@unacasa`; or the server alone: `claude mcp add --transport http unacasa https://mcp.unacasa.es/mcp` (see [claude-code.md](claude-code.md)) |
| Cursor | copy [cursor/mcp.json](cursor/mcp.json) to `~/.cursor/mcp.json` or to `.cursor/mcp.json` of the project |
| VS Code (GitHub Copilot agent mode) | copy [vscode/mcp.json](vscode/mcp.json) to `.vscode/mcp.json` |
| Windsurf | merge [windsurf/mcp_config.json](windsurf/mcp_config.json) into `~/.codeium/windsurf/mcp_config.json` |
| ChatGPT | Settings → Connectors → Advanced → Developer mode → Create: name `unacasa`, MCP server URL `https://mcp.unacasa.es/mcp`, authentication OAuth or none ([chatgpt.md](chatgpt.md)) |
| A client that only speaks stdio | `npx -y mcp-remote https://mcp.unacasa.es/mcp` as the command ([stdio-bridge.md](stdio-bridge.md)) |

A first question to try: *"What do you know about Calle Zurbano 56, Madrid? Give the year, the energy class, the flood class and the estimated value with its range, and cite the sources."*

Rules the assistant should follow (see [../AGENTS.md](../AGENTS.md)): resolve an address or a point before asking for facts; ask for a preset or a field group, not everything; read the `status` of each field (`absent` is not zero); report estimates as estimates with their range; keep the citation.
