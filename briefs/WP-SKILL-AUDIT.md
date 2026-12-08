# WP-SKILL — audit Signal-Server + smraMap for qgis-headless-gis skill additions

You are the only writer for `briefs/WP-SKILL-PROPOSAL.md` in this repo. Do NOT edit any other file,
any other repo, git, or the skill under ~/.agents/skills/. You may read anywhere you need.

Current date: 2026-12-07.

## Objective
Produce a skill-addition proposal: `briefs/WP-SKILL-PROPOSAL.md` (this repo). The lead will review it
and apply the skill edits. The proposal must be fully self-contained — not a pointer to files you read.

## Steps
1. Read the existing skill: /home/rick/.agents/skills/qgis-headless-gis/SKILL.md
   (the "qgis-headless-gis" skill). Note what it already covers well so nothing is duplicated.
2. Audit THIS repo (/home/rick/data/research/Signal-Server) for mapping/QGIS lessons — focus on
   every piece of the build: intensity-raster decoding, stepped single-hue ramps, QgsPalettedRasterRenderer
   exactness, grayscale OpenTopoMap basemap, the multipage US Letter report (QgsLayoutItemMap/Label/Page,
   scene positions, pagePositionToLayoutPosition, setFixedSize/setPos ordering, PDF export + AlwaysText,
   pdftoppm+PIL verification), RGBA GeoTIFF CalTopo exports (alpha nodata, axis-aware CRS).
   Read: QGIS_scripts/*.py, CHECKPOINT.md, README.md, docs/REDO_INSTRUCTIONS.md, briefs/ (esp. WP-CALTOPO.md,
   WP5/WP6/WP7/WP8/WP12/WP10 if present), LOG.md, CHANGELOG.txt, SMRA_Repeaters/README.md (untracked, may
   be briefly read).
3. Audit smraMap (/home/rick/data/research/smraMap) — same lens: what mapping/print lessons did the
   privacy-aware EOC project teach?
   IN SCOPE: PLAN.md, CHECKPOINT.md, CONTRIBUTING.md, CONTRIBUTING.md, briefs/*.md (skim), data/README_DATA.md
   (only process sections), gis/*.md if present, print/ if it contains docs/scripts (print/**/*.md, not data).
   OUT OF SCOPE: data/ directory file contents (member data, callsigns, emails, coordinates) — never read
   or quote them; briefs/*.md may contain process content only, not member PII — if a brief contains PII,
   do not include it in the proposal.
4. Write the proposal: briefs/WP-SKILL-PROPOSAL.md, with these sections:
   - "Scope" (2-4 lines, what each repo was checked for)
   - "Audit findings" — lessons, each with file reference (path:line) and a short note on how it was
     learned (script/brief/commit)
   - "Proposed skill additions" — the EXACT markdown to append to qgis-headless-gis/SKILL.md (4-8 new
     subsections, concrete not fluffy, each with a working recipe + pitfall note). Aim for ~100-200
     lines of markdown; keep it tight and skimmable.
   - "Do NOT duplicate" — 3-6 items already in the skill that must not be repeated.
   - "Apply checklist" — for the lead: numbered steps to apply the append.

## Hard limits
- Do NOT edit any file except briefs/WP-SKILL-PROPOSAL.md (create it).
- Do NOT run git add / git commit / git stage.
- Do NOT write to /home/rick/.agents/skills/ or anywhere outside this repo.
- Provenance: every factual claim with file references (path:line). No invented history, no invented
  commands. If something is unclear, say so explicitly instead of guessing.
- Output cap: keep the proposal under 400 lines.

## Finish
- End your reply with a literal "WP-SKILL-DONE" line. Report with:
  hc send t25 "<one-line result>: briefs/WP-SKILL-PROPOSAL.md"
