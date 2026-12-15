# Evidence-linked IR

`mode` is `abstract` or `edit`. Every source has `{id,path,sha256}` and every evidence item has `{id,source_id,locator,quote,claim}`. Physical text locators use `line_start`/`line_end`; the checker confirms location and quote only, while the native Agent judges entailment.

An abstract contains exactly four panels in this order:

1. `question`: the supported scientific question, not a promotional headline.
2. `method`: only stated materials/conditions/comparisons; unknown design details stay unknown.
3. `result`: the core reported values with units; optional `metric` needs its own evidence IDs.
4. `conclusion`: bounded to subjects, conditions and reported metrics; do not upgrade association to causation or significance.

`claim`, `bullets`, `metric`, `takeaway` and `uncertainty` must preserve source qualifiers and missing comparators. Canvas dimensions are physical millimetres and DPI is a positive export setting. `result_bindings` may map requested contract fields to existing JSON pointers; unsupported fields become explicit missing information.

For edits, declare `edit_source_id` and an `edits` list with target IDs, preconditions and evidence. Never change scientific text or numbers without source support.
