# mindmappad skill

Ask your AI agent to "draw a mind map of what we discussed" and get back a link that opens an editable mind map.

- The link opens in [mindmappad](https://mindmappad.github.io/), a free browser editor with no login.
- Nothing is uploaded. The whole map is encoded after the `#` in the link.
- The opened map is saved as a copy in your own browser, so you can edit it freely.

## Install

**Any agent (Claude Code, Codex, Cursor, and more)**

```bash
npx skills add mindmappad/skill
```

**Claude Code plugin**

```
/plugin marketplace add mindmappad/skill
/plugin install mindmappad@mindmappad
```

**Manual copy**

Copy the `skills/mindmappad` folder into your agent's skills folder (for example `~/.claude/skills/`).

## Usage

Say something like this to your agent:

- "Draw a mind map of what we have discussed so far"
- "Summarize this document as a mind map"

The agent turns the content into an outline and replies with one link.

## Use the script alone

It needs only Python 3. There is nothing else to install.

```bash
python3 skills/mindmappad/scripts/mindmap_link.py <<'EOF'
Project kickoff
  Goals
    Launch in March
    100 beta users
  Risks
    Short on people
    Unclear scope
EOF
```

- Show levels with indentation (two spaces) or Markdown headings and lists (`#`, `-`).
- `--lang`: editor language (`en ko es pt ja zh fr de id vi`, default `en`)
- `--title`: map title. If the outline has several top-level lines, this becomes the central topic.

## Good to know

- Anyone with the link can read the map. Keep passwords and personal data out of it.
- Large maps make long links, which some messengers cut off. Around 60 nodes is a safe size.

## License

MIT
