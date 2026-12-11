# Clients that only speak stdio

Some MCP clients start servers as local processes and do not open HTTP connections. Bridge with `mcp-remote` (Node 18 or later):

```json
{
  "mcpServers": {
    "unacasa": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://mcp.unacasa.es/mcp"]
    }
  }
}
```

The bridge opens the browser once for the OAuth sign-in when the client asks for it; without sign-in the anonymous level applies.
