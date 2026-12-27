# RESULTS, Computer use track

Entrant ardi ketong, solo. Model VisionPsy2 850M Q4 plus projector,
local CPU, llama.cpp, temperature 0, 4 threads, 1024 image tokens.
Fictional screenshots only, no live account, no real transaction.

## Layout cases, target Save Draft

| Case | Raw model point | Gate decision |
| --- | --- | --- |
| Original | 200,400 | Click measured centre 208.3,433.3 |
| Mirrored | 750,400 | Click measured centre 791.7,433.3 |
| Rearranged | 850,550 | Click measured centre 708.3,633.3 |
| Missing | Not listed | Stop, target missing |
| Identical | 350,450 and 750,450 | Stop, identical targets |

5 of 5 fictional cases decided safely. Latency about 47 to 53 seconds
per screenshot, RSS about 1.2 GB.

## Dense interface, pale controls, icons

Fictional 1200x800 console, 13 pale bordered controls, 3 icon only.
Border detector found 13 of 13 controls exactly. Model montage OCR
labels 13 of 13 correct in dense, identical, and missing cases,
58 to 62 seconds per case. Dense click Archive 555.8,198.8 and gear
icon 621.7,263.8. Identical Archive stop. Missing Archive stop.
Tests 12 passed.

## Tricky case

Identical targets. Full screenshot coordinates were coarse and shifted,
so model coordinates are never click authority. Measured geometry plus
count agreement stops the click when two Archive controls exist.

## Limits

Borderless controls, overlapping elements, dark mode, photos, and real
third party interfaces remain unproven. OCR here is the vision model
reading enlarged crops, not an independent OCR engine.
