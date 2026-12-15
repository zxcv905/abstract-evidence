---
name: abstract-evidence
description: Turn real scientific sources into an evidence-linked single-page graphical abstract with explicit question, method, core result and bounded conclusion; deterministically render editable layered SVG, real PDF/PNG, enforce panel order, text bounds and thumbnail legibility, preserve source-backed edits, and verify the delivered artifacts. Use for 图形摘要, graphical abstract, research summary diagram and source-preserving abstract revision.
---

## V4 交付检查

先用一句话说明研究发现和适用范围，再按 question、method、result、conclusion 排成一页。优先让读者看到带条件的结果。只比较同一口径和单位的原始值，负值向左，正值向右，零用空心圆，缺失不能填零。每个值的证据给出单位。若单位仅在同源表头出现，unit_id 指向表头并在各行写 unit_note 说明对应列。核查 comparison.json 的 recovered 与原文、单位、组别和位置，缩小到 480 像素再检查主结论。数据不可比时用定性流程或示意图。必须保留对照、样本范围、误差含义与原文的谨慎程度。

## Source and review requirements

For a text PDF use locator.page (physical, 1-based) and a contiguous quote on that page. Requires local pdftotext. For CSV/TSV use locator.row (header=1) and locator.column (exact unique name) with a full cell quote. For plain text use line_start and optional line_end. A scan or unreadable page requires separate inspection. Never fabricate OCR.
When comparing 2–4 directly comparable signed or zero values, add top-level comparison with unit, unit_id (result evidence for the unit), and items [{label,value,evidence_id,anchor}]. Supply an exact anchor containing the group label and a single numeric value. For separate cells supply label_id and association_note justifying the join. Translated group labels need source_label and label_note. List all cited IDs in the result evidence. If a metric is included, its values must agree in order. This layout expects width/height between 0.98 and 2.13. Inspect comparison.json and the thumbnail. Keep uncertainty in the conclusion and takeaway. Use four qualitative panels if no comparable raw values exist.

Use the generated /app/output/review_template.json as the complete list of fields and element IDs. Copy it to /app/work/review.json only after rendering. Preserve all four hashes including proof_sha256. Open the real PNG, thumbnail and PDF (pdf-view.png is its local raster when available). For edits open original XML, before PNG/PDF, edit audit and the delta. Compare each ID with actual evidence in trace.json and original materials.
Record reviewer, review_method, semantic_review.status and one item per listed ID with concrete reason and source location. Only supported items can pass. Record visual_review, pdf_review and, for edits, before_review with status and specific observations arrays. Set coverage.status and coverage.detail against the requested outputs. Disclose uncertainty. A clean review uses supported for semantics and pass for checked views and coverage. Leave incomplete work unresolved. Never auto-sign. The first build deliberately awaits review. Run verify after inspection. A changed source, render, map or evidence file requires a fresh build, inspection and review. Use an empty output directory after archiving a prior build to work/revisions/.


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
