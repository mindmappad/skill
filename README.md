# mindmappad skill

Ask your AI agent to "draw a mind map of what we discussed" and an editable mind map opens in your browser, with a link you can share.

- The link opens in [mindmappad](https://mindmappad.com/), a free browser editor with no login.
- The link is short (about 58 characters) whatever the size of the map. The map is encrypted on your machine before it is stored, and the key stays after the `#` in the link, which browsers never send to a server. The map title is stored unencrypted so that chat apps can show it in the link preview.
- Pass `--long` to store nothing: the whole map is then encoded after the `#` in a long link.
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

The agent turns the content into an outline, opens the map in your default browser, and replies with the link.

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
- Add an image with `![](https://…)` in front of a node and a link with `[text](https://…)`. A node can be an image alone.
- The map opens in the radial layout; switch the layout in the editor at any time.
- `--lang`: editor language of a long link (`en ko es pt ja zh fr de id vi`, default `en`). A short link opens in the language of the browser.
- `--long`: store nothing on the server and put the whole map in the link.
- `--title`: map title. If the outline has several top-level lines, this becomes the central topic.
- `--no-open`: only print the link. By default the link also opens in your default browser (skipped over SSH, in CI, and on machines without a desktop).

## Good to know

- Anyone with the link can read the map. Keep passwords and personal data out of it.
- A short link that is never opened is deleted after 30 days; once opened, it is kept until it has not been opened for one year.
- When the short link cannot be made (offline, or the server is busy), the script prints the long link instead. Large maps make long links, which some messengers cut off.

## License

MIT
