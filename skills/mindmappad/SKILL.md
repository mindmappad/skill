---
name: mindmappad
description: Turn the current conversation, a document, or any topic into a mind map and return a link that opens it in a free browser editor (no login, no upload — the whole map lives inside the link). Use when the user asks to "draw a mind map", "mind map this", "summarize this as a mind map", "turn this into a mind map", or wants a visual outline of what was discussed.
---

# Mind map link

Build a mind map from what the user asked about and hand back one link. The link opens an editable copy at https://mindmappad.github.io/ — nothing is uploaded; the map is encoded in the part of the link after `#`.

## Steps

1. **Decide the content.** If the user said "what we talked about so far", use the conversation. Otherwise use the document or topic they named.
2. **Write an outline.** One root line, then children indented by two spaces per level. Markdown headings and `- ` bullets also work.
   - Root: the subject in a few words.
   - 3–7 main branches, 2–5 items under each, at most 4 levels deep.
   - Each node is a short phrase, not a sentence. Aim for 60 nodes or fewer so the link stays short.
   - Write nodes in the language the user is speaking.
3. **Make the link.** Pipe the outline to the script that sits next to this file:

   ```bash
   python3 scripts/mindmap_link.py --lang en <<'EOF'
   Project kickoff
     Goals
       Launch by March
       100 beta users
     Risks
       Small team
       Unclear scope
   EOF
   ```

   - `--lang` picks the editor language: `ko en es pt ja zh fr de id vi`. Match the user's language; use `en` when it is not in the list.
   - `--title "..."` sets the map title (default: the root line). It is required when the outline has more than one top-level line; it then becomes the root.
   - The script needs only Python 3 and its standard library.
4. **Reply** with the link on its own line and a one-line description of what the map covers. Do not paste the outline again unless asked.

## Rules

- Never build the link by hand. The part after `#` is deflate-compressed and base64url-encoded; guessing it produces a broken link. Always run the script.
- If the script prints a warning about link length, trim the outline and run it again.
- The link contains the map's text. Leave out secrets, credentials, and personal data, and mention to the user that anyone with the link can read the map.
- If Python is unavailable, say so and give the outline as text instead; the user can paste it into the editor (it accepts pasted outlines).
