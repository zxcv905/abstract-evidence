---
name: abstract-evidence
description: Turn real scientific sources into an evidence-linked single-page graphical abstract with explicit question, method, core result and bounded conclusion; deterministically render editable layered SVG, real PDF/PNG, enforce panel order, text bounds and thumbnail legibility, preserve source-backed edits, and verify the delivered artifacts. Use for 图形摘要, graphical abstract, research summary diagram and source-preserving abstract revision.
---

Read the actual scientific material. The native Agent performs scientific interpretation; scripts only validate evidence locations, lay out the supplied IR, render and inspect artifacts. Never infer scientific claims from filenames, case IDs, templates or domain labels.

## Workflow

1. Read `/input/case.json`, `/input/task.md`, all attachments and any resource specification. Preserve `case_id`, `output_contract`, language, physical dimensions, formats and required filenames. Use the installed Skill directory (normally `/skills/weekly-skill`) in commands. Inputs are immutable; use `/app/work` and `/app/output`.
2. Run `python /skills/weekly-skill/run.py prepare --case /input/case.json --work /app/work --out /app/output`. Read `materials.json` and `probe.json`; inspect source PDFs/figures natively rather than treating missing text extraction as missing evidence.
3. Read [rules/ir.md](rules/ir.md). Write `/app/work/abstract_ir.json` with source SHA-256, physical locators and verbatim evidence. Each of `question`, `method`, `result`, `conclusion` needs explicit panel evidence. Keep raw values and units separate from computed values; do not invent effect sizes, mechanisms, statistics or missing comparators. Record unknowns and their blocking state.
4. Run `python /skills/weekly-skill/run.py build --case /input/case.json --ir /app/work/abstract_ir.json --work /app/work --out /app/output`. Exit 2 means a blocking input/IR/export problem; exit 1 commonly means artifacts exist but native review is still required. Read `diagnostics.json` before repairing; never bypass a failed check.
5. Open the actual `figure.png` and PDF at readable size and as a thumbnail. Follow [rules/review.md](rules/review.md), check every panel against its evidence and write `/app/work/review.json` with current SVG/IR/PNG hashes. Structural checks cannot establish scientific entailment.
6. Run `python /skills/weekly-skill/run.py verify --case /input/case.json --work /app/work --out /app/output --review /app/work/review.json`. Reinspect after every rebuild. Preserve an honest partial `result.json` if source support or export remains blocked.

For an existing SVG, use `mode: edit`, declare `edit_source_id` and bounded `set_text`/`set_attribute`/`set_geometry` edits with evidence. The renderer preserves non-target XML, emits before/after artifacts and an edit audit. Review both before and after; use regeneration only when no starting SVG is supplied.

## Delivery

Return the real editable `figure.svg`, `figure.pdf`, `figure.png`, `figure_ir.json`, layout/thumbnail record and `result.json`; include `edit_audit.json` for edits. Do not claim official Harness performance, independent review or human approval from development tests.
