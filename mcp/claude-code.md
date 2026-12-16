# Claude Code

## With the plugin

The plugin installs the server and the skill together:

```
claude plugin marketplace add unacasa/integrations
claude plugin install unacasa@unacasa
```

`/mcp` inside Claude Code then lists the server of the plugin; choose *Authenticate* to sign in with your unacasa account and use its quota, or use it anonymously (20 calls a day). The skill is `/unacasa:property-data`. `claude plugin update unacasa@unacasa` gets a new version. The files are in [`../plugins/unacasa`](../plugins/unacasa).

## Without the plugin

Add the server for the current project (saved in `.mcp.json`, shared with the team) or for you alone (`--scope user`):

```
claude mcp add --transport http unacasa https://mcp.unacasa.es/mcp
claude mcp add --transport http --scope user unacasa https://mcp.unacasa.es/mcp
```

Then `/mcp` inside Claude Code lists the server; choose *Authenticate* to sign in with your unacasa account and use its quota, or use it anonymously (20 calls a day).

The equivalent `.mcp.json` of a project:

```json
{
  "mcpServers": {
    "unacasa": { "type": "http", "url": "https://mcp.unacasa.es/mcp" }
  }
}
```

Put the [skill](../skills/unacasa-data/SKILL.md) in `.claude/skills/unacasa-data/SKILL.md` so Claude Code knows when and how to use the tools.
