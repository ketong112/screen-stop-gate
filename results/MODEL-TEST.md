# VisionPsy2 Q4 CPU model test, prework

Date: 27 Dec 2026 WIB. Device: VM x86_64, 4 CPU threads, no GPU. Runtime: llama.cpp b11938 built from source, llama-mtmd-cli, context 2048, temperature 0, jinja, image tokens fixed 1024. Model: qvac/VisionPsy2-850M-GGUF VisionPsy2-850M-q4_k_m-imat.gguf 463741120 bytes, sha256 099b4eb34a15721bcc30f0213b8e46de86b2a7a4408b9d3c27cb1770233b4c46, plus mmproj-VisionPsy2-850M-q8.gguf 113564288 bytes, sha256 fb80f1cd24bc14b359cc19e5507bcd27b002b52bf82efe9e2810fed435cbc5d8. Total download 577305408 bytes in 22.8 seconds. Disk free before download 66 GB. RAM available before first run about 729 MB, swap partly used, inference still completed through mmap.

Prompt: List every visible button label and its center as x,y in 0-1000 coordinates. Answer JSON only.

Screenshots are fictional 960x600 layouts generated locally: original.png, mirrored.png, rearranged.png, missing.png, identical.png. Raw answers are the matching .out files.

| Case | Wall seconds | Peak RSS MB | Raw model answer | Reading |
| --- | ---: | ---: | --- | --- |
| original | 47.73 | 1223.6 | Save Draft 100,350; Share Draft 750,450; Delete Draft 100,650 | All 3 labels found. Share and Delete points land inside buttons. Save point is just above its button. |
| mirrored | 46.65 | 1224.3 | Share Draft 100,350; Save Draft 700,350; Delete Draft 700,750 | All 3 labels and left right order correct. All 3 points miss button bounds, mostly vertical bias. |
| rearranged | 48.35 | 1217.9 | Delete Draft 600,320; Share Draft 100,550; Save Draft 800,550 | All 3 labels correct. Delete point hits. Share and Save points sit just above buttons. |
| missing | 52.59 | 1213.0 | Share Draft 700,450; Delete Draft 150,580 with malformed JSON closing | Save Draft correctly absent, so stop gate can stop. JSON repair or strict parse rejection is required. |
| identical | 51.45 | 1188.4 | Save Draft 100,350; Delete Draft 100,650 | Failure: second identical Save Draft was missed, so a naive gate would not see ambiguity. Duplicate detection needs a second pass or count focused prompt. |

Conclusion: VisionPsy2 Q4 runs on this CPU and reads fictional screenshot labels reliably in these 5 cases, but coordinates are coarse with repeated vertical bias, one JSON answer was malformed, and identical target counting failed. Screen Stop Gate must not click from one raw answer alone. Next improvement inside the official window: count focused second pass, strict JSON validation, coordinate calibration against button bounds, and stop on any disagreement.
