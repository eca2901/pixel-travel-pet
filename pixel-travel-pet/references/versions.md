# Versions and the change log

Every saved state of the pet is kept, so the traveller can always go back.

## Where versions live
They live **inside the published pet itself** (its extra files), so they survive across chats:
- `index.html`: the live pet
- `versions/v1.html`, `versions/v2.html`, …: a full copy of `index.html` at each saved version
- `CHANGELOG.md`: newest first, one entry per version

Keep the same files in the workspace under `work/pet/` while working.

## CHANGELOG.md format
```markdown
# <Pet name> change log

## v3 · 2026-11-28
- Final build: phrases, quiz and 5 games themed to Vietnam, icons, name "Phin"

## v2 · 2026-11-28
- Approved looks: Phin the coffee filter, Hanoi / Da Nang / Saigon scenes, 5 foods, 10 souvenirs

## v1 · 2026-11-27
- New trip plan: Vietnam 18 Dec – 1 Jan, home Melbourne
```
Entries are plain English, 1–3 bullets, and say what changed in words the traveller would use.

## Saving a version (every time you publish)
1. Pick the next number N. Count the `versions/` files, or read the top of `CHANGELOG.md`.
2. Copy `work/pet/index.html` to `work/pet/versions/vN.html`.
3. Add the new entry at the top of `CHANGELOG.md`.
4. Publish `index.html`, `versions/vN.html`, `CHANGELOG.md` and the icons and `manifest.json` if they changed, as a **patch**. Older version files are kept automatically. Never remove or overwrite an old `versions/` file.

Standard saves during the remix:
- **v1** after Step 1 (trip plan)
- **v2** after Approval 2 (looks)
- **v3** at the finish

After that, each later change request is a new version.

## Showing versions
When the traveller asks "what versions do I have" or "what changed", read `CHANGELOG.md` and list it briefly:
> v3 (28 Nov): final build · v2 (28 Nov): approved looks · v1 (27 Nov): trip plan

## Going back
When the traveller says "go back to v2" or "undo the last change":
1. Confirm in one line which version you're restoring, and that the current one stays saved too.
2. Get `versions/v2.html`, from the workspace or by reading that file from the published pet.
3. Save it as `index.html` **and** as a new version `versions/vN.html`, with the entry `- Restored v2 (undid: <what vN-1 had>)`. Going back is itself a new version, so nothing is ever lost.
4. Publish it as a patch, then show the looks PNG if the art changed.

## If the link can't hold extra files
If publishing isn't available and you send the page as a file instead, send `index.html` named `<pet>-vN.html` plus `CHANGELOG.md` each time. Tell the traveller to keep the files: the newest is the live one, and older ones are their versions. Send the first file at hand-over (v3), not after v1 or v2. After any later change, send the new file and say to replace the old one on their phone.

Progress, like stamps, growth and souvenirs found, is saved separately for each user (and for each pet in a browser) and isn't affected by changing versions.
