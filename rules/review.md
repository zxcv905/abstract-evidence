# Current review protocol

Use the generated /app/output/review_template.json as the complete list of fields and element IDs. Copy it to /app/work/review.json only after rendering. Preserve all four hashes including proof_sha256. Open the real PNG, thumbnail and PDF (pdf-view.png is its local raster when available). For edits open original XML, before PNG/PDF, edit audit and the delta. Compare each ID with actual evidence in trace.json and original materials.
Record reviewer, review_method, semantic_review.status and one item per listed ID with concrete reason and source location. Only supported items can pass. Record visual_review, pdf_review and, for edits, before_review with status and specific observations arrays. Set coverage.status and coverage.detail against the requested outputs. Disclose uncertainty. A clean review uses supported for semantics and pass for checked views and coverage. Leave incomplete work unresolved. Never auto-sign. The first build deliberately awaits review. Run verify after inspection. A changed source, render, map or evidence file requires a fresh build, inspection and review. Use an empty output directory after archiving a prior build to work/revisions/.

# Native review and delivery

Open the current full-size PNG, a thumbnail, and the actual PDF rendered to an image. Reread every cited source location and all four panels. Check the title, panel order, all numeric values/units, missing comparators, conclusion scope, text overflow, line breaks, arrow direction, fonts and canvas boundaries. For edits, also open original/before artifacts and inspect the non-target audit.

Write `review.json` with current `figure_sha256`, `ir_sha256`, `preview_sha256`, honest reviewer identity/method, one supported semantic item per panel or edit target, separate `visual_review` and `pdf_review` observations, coverage and uncertainty. Never prefill a pass or describe the same Agent as independent/human review. Any rebuild invalidates the review hashes.

Keep `complete`, `incomplete`, `blocked` and `failed` distinct. A complete result requires real SVG/PDF/PNG, no failed checks, no unresolved blocking uncertainty and a valid output contract. A thumbnail/font check is a layout test, not proof of scientific correctness or official Harness performance.
