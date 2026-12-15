# Evidence-linked IR

`mode` is `abstract` or `edit`. Every source has `{id,path,sha256}` and every evidence item has `{id,source_id,locator,quote,claim}`. Physical text locators use `line_start`/`line_end`; the checker confirms location and quote only, while the native Agent judges entailment.

An abstract contains exactly four panels in this order:

1. `question`: the supported scientific question, not a promotional headline.
2. `method`: only stated materials/conditions/comparisons; unknown design details stay unknown.
3. `result`: the core reported values with units; optional `metric` needs its own evidence IDs.
4. `conclusion`: bounded to subjects, conditions and reported metrics; do not upgrade association to causation or significance.

`claim`, `bullets`, `metric`, `takeaway` and `uncertainty` must preserve source qualifiers and missing comparators. Canvas dimensions are physical millimetres and DPI is a positive export setting. `result_bindings` may map requested contract fields to existing JSON pointers; unsupported fields become explicit missing information.

For edits, declare `edit_source_id` and an `edits` list with target IDs, preconditions and evidence. Never change scientific text or numbers without source support.


## Additional supported fields

For a text PDF use locator.page (physical, 1-based) and a contiguous quote on that page. Requires local pdftotext. For CSV/TSV use locator.row (header=1) and locator.column (exact unique name) with a full cell quote. For plain text use line_start and optional line_end. A scan or unreadable page requires separate inspection. Never fabricate OCR.
When comparing 2–4 directly comparable signed or zero values, add top-level comparison with unit, unit_id (result evidence for the unit), and items [{label,value,evidence_id,anchor}]. Supply an exact anchor containing the group label and a single numeric value. For separate cells supply label_id and association_note justifying the join. Translated group labels need source_label and label_note. List all cited IDs in the result evidence. If a metric is included, its values must agree in order. This layout expects width/height between 0.98 and 2.13. Inspect comparison.json and the thumbnail. Keep uncertainty in the conclusion and takeaway. Use four qualitative panels if no comparable raw values exist.
