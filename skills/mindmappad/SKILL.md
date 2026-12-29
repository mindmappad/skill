---
name: mindmappad
description: Turn the current conversation, a document, or any topic into a mind map, open it in the user's default browser, and return the link to a free browser editor (no login, no upload — the whole map lives inside the link). Use when the user asks to "draw a mind map", "mind map this", "summarize this as a mind map", "turn this into a mind map", or wants a visual outline of what was discussed.
---

# Mind map link

Build a mind map from what the user asked about, open it in the user's default browser, and hand back one link. The link opens an editable copy at https://mindmappad.com/ — nothing is uploaded; the map is encoded in the part of the link after `#`.

## Steps

1. **Decide the content.** If the user said "what we talked about so far", use the conversation. Otherwise use the document or topic they named.
2. **Write an outline.** One root line, then children indented by two spaces per level. Markdown headings and `- ` bullets also work.
   - Root: the subject in a few words.
   - 3–7 main branches, 2–5 items under each, at most 4 levels deep.
   - Each node is a short phrase, not a sentence. Aim for 60 nodes or fewer so the map stays readable.
   - Write nodes in the language the user is speaking.
   - To show an image on a node, start the line with `![](https://image-address)`; the text after it is optional. To make a node a link, write it as `[text](https://address)`. Both can be combined: `![](https://image) [text](https://address)`. Use only addresses you actually found; never invent one.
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
   - The map opens in the radial layout.
   - The script prints the link and opens it in the default browser of the machine it runs on. On a machine without a desktop (SSH, CI, a sandbox) it only prints the link. Pass `--no-open` if the user asked for the link only.
   - The second output line (stderr) says whether the browser was opened.
   - The script stores the encrypted map on mindmappad.com and prints a short link. If that fails it prints a long link that holds the whole map; both open the same map. Pass `--long` when the user wants nothing stored on a server.
   - The script needs only Python 3 and its standard library.
4. **Reply** with the link on its own line and a one-line description of what the map covers. Say that the map was opened in the browser only when the script reported `opened in the default browser`. Do not paste the outline again unless asked.

## Rules

- Never build the link by hand. The part after `#` is a key or compressed data; guessing it produces a broken link. Always run the script.
- Give the link exactly as printed, including the part after `#`. Without it the map cannot be opened.
- If the script prints a warning about link length, trim the outline and run it again.
- Anyone with the link can read the map. Leave out secrets, credentials, and personal data, and mention to the user that anyone with the link can read the map.
- If Python is unavailable, say so and give the outline as text instead; the user can paste it into the editor (it accepts pasted outlines).
