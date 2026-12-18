# Write & Sepia calibration

Start from the workflow's target register: [7:2:1 Recap](../styles/recap.md) for talks, panels, and recordings; [explainer](../styles/explainer.md), [essay](../styles/essay.md), [feature](../styles/feature.md), or [personal](../styles/personal.md) for standalone authored articles (never carrying over facts from style samples). Assume the reader has no access to the raw recording or slide deck.

1. **Continuous pure-article prose (zero report or study-note residue)**:
   - Carry explanations and multi-route comparisons inside flowing narrative paragraphs. Avoid equal-length sections, forced transitions, PR résumé openings, and closing checklist recaps; end cleanly where the evidence ends.
   - On `Recap` pieces, strictly ban Markdown summary tables (`| --- |`), bold-lead bullet-list dumps, chronological throat-clearing ("At a recent gathering...", "On the next slide..."), theatrical 1st/2nd/3rd-person room commentary ("sunlight through curtains", "front row shouted", "room laughed"), bureaucratic Q&A transition preambles, and monospace code backticks around non-code terms (write plain PCSK9 and N=157).
   - Leave on-site room photographs uncaptioned; write short, plain evidence captions strictly for data charts, clinical scans, and mechanism slides. Reserve `> ` blockquotes strictly for timestamp-verified verbatim speaker statements, and append a calm one-line italic disclaimer on clinical, health, legal, or financial pieces.
2. **Mandatory Sepia calibration ([Sepia](../../sepia/SKILL.md))**:
   - Run the non-fiction Sepia passes before finalizing: [professional-pass](../../sepia/references/professional-pass.md), [journalism](../../sepia/references/domains/journalism.md), and [style-pass](../../sepia/references/style-pass.md), plus [Chinese calibration](../../sepia/references/languages/zh.md) whenever writing in Chinese.
   - Strip AI prose tells, clause-initial connective chains (`此外`, `与此同时`, `总而言之`, `值得注意的是`), dummy verbs (`进行探讨`, `加以说明`, `进一步校准`), nominalized `○○性/○○化/○○策略` abstractions, `不是…而是…` clusters, and `坦言` overuse. Vary sentence length naturally across paragraphs and delete filler rather than padding transitions.
3. **Headings & portable format**:
   - Write the plain single-clause colon-free title (`<= 14` Chinese characters or `<= 8` English words on `Recap` pieces) and separate one-sentence standfirst after drafting the body. Ensure every `##` heading is a clean, colon-free declarative phrase.
   - Protect exact numbers, units, trial names, image IDs, live links, and verbatim quotes throughout Sepia edits. Use [portable article JSON](../references/article.md) when rendering offline HTML, keeping the private working ledger out of reader-facing prose.
