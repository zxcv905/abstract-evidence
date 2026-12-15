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
