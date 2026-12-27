# Screen Stop Gate

Local computer use safety gate for QVAC VisionPsy2, Computer use track,
VisionPsy Hackathon: Build Agents That See. Entrant: ardi ketong, solo.

VisionPsy2 850M Q4 runs locally on CPU and reads a fictional screenshot.
A deterministic gate decides click or stop. It clicks only when exactly
one matching target passes strict JSON, count agreement, one to one
assignment, confidence, and screenshot bounds checks. The click point is
the measured control centre, never the raw model coordinate. Missing
target, identical targets, low confidence, malformed JSON, count
mismatch, or out of bounds coordinates stop before click.

## Setup

Python 3.12, numpy, Pillow. Model: qvac/VisionPsy2-850M-GGUF,
q4_k_m-imat about 464 MB plus q8 mmproj about 114 MB, Apache 2.0,
run with llama.cpp CPU, 4 threads, temperature 0, 1024 image tokens.
Device used for results: Linux VM, CPU only, no GPU.

## Run

python3 -m pytest -q tests
python3 src/make_dense_fixtures.py

Prompt role: the model lists every visible control label and icon with
numeric x y in strict JSON, counting identical labels separately.
Tool roles: VisionPsy2 proposes labels, the border geometry detector
measures control rectangles, the gate alone authorises a click.

## Results

See RESULTS.md. Demo video: demo.mp4 in this repo.
Proof images: assets/proof-contact-sheet.png, assets/dense-proof.png.

## Honest limit

Grounding products such as UI-TARS, SeeClick, OS-Atlas, and OmniParser
already exist and are stronger. This is not a better grounding model
claim. The wedge is a tiny local model with explicit stop before click
evidence on ordinary hardware. Proven on fictional saturated buttons
and fictional pale bordered controls. Borderless controls, overlap,
dark mode, and real third party interfaces remain unproven.
