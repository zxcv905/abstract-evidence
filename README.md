# 图形摘要

把研究问题、比较设计、原始结果和结论范围组织在一页。支持按 PDF 实际页码、文本行和 CSV/TSV 单元格核对引用。对相同单位的结果提供可编辑的零基线比较图。检查 comparison.json、缩略图及 PDF。缺乏原始数值、可比性或单位时保留定性图文，不推算结果。

Use the generated /app/output/review_template.json as the complete list of fields and element IDs. Copy it to /app/work/review.json only after rendering. Preserve all four hashes including proof_sha256. Open the real PNG, thumbnail and PDF (pdf-view.png is its local raster when available). For edits open original XML, before PNG/PDF, edit audit and the delta. Compare each ID with actual evidence in trace.json and original materials.
Record reviewer, review_method, semantic_review.status and one item per listed ID with concrete reason and source location. Only supported items can pass. Record visual_review, pdf_review and, for edits, before_review with status and specific observations arrays. Set coverage.status and coverage.detail against the requested outputs. Disclose uncertainty. A clean review uses supported for semantics and pass for checked views and coverage. Leave incomplete work unresolved. Never auto-sign. The first build deliberately awaits review. Run verify after inspection. A changed source, render, map or evidence file requires a fresh build, inspection and review. Use an empty output directory after archiving a prior build to work/revisions/.

# Abstract-Evidence

Offline graphical-abstract Skill. A native Agent writes evidence-linked IR; a deterministic renderer produces a four-panel, single-page graphical abstract. It checks physical text bounds, thumbnail font size, editable SVG structure, source hashes and export integrity. No rule-based script pretends to extract the science.

## Runtime

Production inputs `/input`, work `/app/work`, output `/app/output`; all paths are CLI-configurable for development. Python 3 must provide Pillow, fontTools and Matplotlib. Poppler (`pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`) is used for real PDF checks/previews. CairoSVG is optional; the included strict SVG adapter is the offline fallback. No runtime network installation is performed.

```bash
python run.py probe --out /app/output
python run.py prepare --case /input/case.json --work /app/work --out /app/output
python run.py build --case /input/case.json --ir /app/work/abstract_ir.json --work /app/work --out /app/output
python run.py verify --case /input/case.json --work /app/work --out /app/output --review /app/work/review.json
```

The bundled example is explicitly synthetic and contains only text. From the installed Skill directory, use `examples/case.json`, `examples/ir.json`, and separate work/output directories. `build` exit 1 before a native review is expected; exit 0 is reserved for complete, reviewed delivery.

## Scope

The tested renderer uses the required question/method/result/conclusion reading order, concise claims/bullets and an optional source-backed highlighted metric. It deliberately refuses overfull panels rather than clipping text. Arbitrary journal-specific infographic templates, photographic manipulation and fully automatic scientific extraction are not claimed. Existing-SVG edits support only declared safe operations; unsupported geometry must be reported as partial.
