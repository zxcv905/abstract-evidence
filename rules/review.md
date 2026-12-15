# Native review and delivery

Open the current full-size PNG, a thumbnail, and the actual PDF rendered to an image. Reread every cited source location and all four panels. Check the title, panel order, all numeric values/units, missing comparators, conclusion scope, text overflow, line breaks, arrow direction, fonts and canvas boundaries. For edits, also open original/before artifacts and inspect the non-target audit.

Write `review.json` with current `figure_sha256`, `ir_sha256`, `preview_sha256`, honest reviewer identity/method, one supported semantic item per panel or edit target, separate `visual_review` and `pdf_review` observations, coverage and uncertainty. Never prefill a pass or describe the same Agent as independent/human review. Any rebuild invalidates the review hashes.

Keep `complete`, `incomplete`, `blocked` and `failed` distinct. A complete result requires real SVG/PDF/PNG, no failed checks, no unresolved blocking uncertainty and a valid output contract. A thumbnail/font check is a layout test, not proof of scientific correctness or official Harness performance.
