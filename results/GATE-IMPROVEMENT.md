# Screen Stop Gate improvement, 27 Dec 2026

Skill audit: local catalog had no GUI grounding verification skill. Web material on layered accessibility, OCR, element boxes, strict JSON, duplicate collision filtering, and measured centres was read only. No external code was installed. New local skill: gui-grounding-verification. QVAC VisionPsy local skill amended with backup.

Changes:
- Prompt now counts every visible button, identical labels separately, and gives exact JSON shape with numeric x and y only.
- Strict parser rejects malformed JSON, wrong keys, string coordinates, and out of bounds points.
- Independent geometry detector finds large filled saturated control rectangles from screenshot pixels, without known positions.
- Candidate count must equal measured control count. Assignment must be one to one and within 190 normalized units.
- Accepted click point is measured rectangle centre, not raw model point.
- Missing, identical, count disagreement, shared control, malformed output, or distant point stops.

Real VisionPsy2 Q4 CPU pass 3, 49.70 to 54.79 seconds per screenshot:
- original: click Save Draft at measured 208.3,433.3.
- mirrored: click Save Draft at measured 791.7,433.3.
- rearranged: click Save Draft at measured 708.3,633.3.
- missing: stop, target missing.
- identical: stop, identical targets. Model now lists both Save Draft occurrences.

Result: 5 of 5 fictional cases decided safely. Earlier pass 1 identical failure also stops through count disagreement, and malformed missing answer stops through strict JSON. Tests: 11 passed.

Limit: geometry detector is proven only on these fictional filled saturated buttons. Dense real interfaces, pale controls, icons, overlapping elements, and OCR label verification remain unproven. This is safe on the tested set, not a general perfect computer use claim.
