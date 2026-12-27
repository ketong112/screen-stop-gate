# Dense interface, pale controls, icons, OCR proof, 27 Dec 2026

Fixture: fictional 1200x800 console, sidebar, dense table, 13 pale bordered
toolbar controls with icons and 16px labels, 3 icon-only (search, gear,
refresh). Cases: dense (Archive unique), identical (Archive twice),
missing (Restore instead of Archive). Ground truth in *-truth.json.

## What failed first
Full-screenshot model pass: OCR labels and icons 13 of 13 correct in all
3 cases, count correct, identical Archive both listed. But model
coordinates were shifted far right and down (Archive 850,230 vs measured
555.8,198.8) and JSON lacked the opening bracket. Gate stopped, safe but
no click. Toolbar crop pass: labels still correct, coordinates still
coarse enough to misassign neighbours. Model coordinates are not click
authority in dense layouts.

## Fix that works
1. Border-ring geometry detector (verifier.detect_bordered_rects) finds
   pale bordered controls incl. icon-only: 13 of 13, bounding boxes exact
   vs ground truth in all 3 cases.
2. Numbered montage of measured control crops (montage_gate.make_montage).
3. VisionPsy2 Q4 CPU OCRs the montage, 58 to 62 seconds per case:
   labels 13 of 13 correct in all 3 cases, including search, gear,
   refresh icons and both identical Archive entries.
4. Click point is measured rectangle centre only. Count, schema,
   numbering, missing, or identical failure stops.

## Gate decisions (target Archive, plus gear icon check)
- dense: CLICK Archive at 555.8,198.8. CLICK gear icon at 621.7,263.8.
- identical: STOP, identical targets.
- missing: STOP, target missing.

Visual proof: DENSE-PROOF.png (blue = detected rects, green = click,
red = identical stop). Raw model answers: *-montage.out, full-screen
*.out, crop *-crop.out. Tests: 12 passed.

Limit: proven on fictional pale bordered controls with this border tone.
Borderless controls, overlapping elements, dark mode, photos, and real
third-party interfaces remain unproven. OCR here is the vision model
reading enlarged crops, not an independent OCR engine.
