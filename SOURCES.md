## 本轮方法参考

只研究公开工作方法，统一由本地独立实现。未复制项目代码、提示词、示例资产或模板，未运行上游脚本。引用并不表示拥有再分发授权。

- [wxbde/graphical-abstract-skill](https://github.com/wxbde/graphical-abstract-skill/blob/cab68ff7819eb79f938a537a6524dbb22c705ce7/SKILL.md) · 按研究问题和数据类型选择结构，优先让读者读到真正有证据的核心结果。
- [Haojae/scipilot-figure-skill](https://github.com/Haojae/scipilot-figure-skill/blob/43098ddb9e6a6d142218540c114f9ed38922fc42/SKILL.md) · 多系列读数必须保留单位、误差定义和实际样本来源。

# Method provenance for the current revision

[K-Dense-AI/scientific-agent-skills / docs/skill-guides/scientific-slides.md](https://github.com/K-Dense-AI/scientific-agent-skills/blob/157fc7be3a4b6784821be0b58fa19d69b26990e0/docs/skill-guides/scientific-slides.md#L16-L35) at 157fc7be3a4b6784821be0b58fa19d69b26990e0, Git blob 47a242c2bfb32e723749676474bad6bd4ced13c5. No file-specific license relied upon. No text or template was incorporated.

The emphasis on one main finding and a bounded interpretation informed the single-page hierarchy. Consulted for design only. No source files, fragments, prompts, assets or executable dependencies were imported from this repository. All new runtime logic was written locally. Runtime is offline.

## Earlier submission history (claims below refer to the earlier version only)

# Sources and implementation provenance

- Competition task and supplied prompt documents are implementation requirements, not scientific evidence and not bundled here.
- `lib/core.py` and `lib/graphics.py` are self-authored utility code copied from the author's own Task 03 candidate and adapted for this independent Skill; there is no cross-task runtime import or external project dependency.
- `lib/abstract.py`, `run.py`, schemas, rules and examples were implemented for this task.
- Matplotlib, Pillow and fontTools are used through their installed APIs; Poppler and optional CairoSVG are host tools. No external scientific figure, template, credential or hidden case is embedded.
- Both development examples are invented synthetic materials. Their numeric values are not experimental results and must not be cited as research findings.
