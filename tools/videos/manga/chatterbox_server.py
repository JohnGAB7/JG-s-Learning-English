#!/usr/bin/env python3
"""Small Chatterbox server for render_manga.py (voices of John and Marvette, JG, 2026-12-14, 15:41).

Runs in its own Python environment (JGLE_CHATTERBOX_PYTHON), like Actu-Basics (production/lmec/chatterbox_serveur.py):
the model loads once, then each JSON line on stdin {"texte", "reference", "destination"} is written as a mono
16-bit WAV, and one JSON line {"ok": ...} is answered on stdout. Same settings as the English voice of Actu-Basics
(production/tts.yaml): Chatterbox Multilingual V3, CPU, expressiveness 0.6, cfg 0.5, seed 7.
"""
from __future__ import annotations

import json
import sys
import wave


def main() -> int:
    import numpy as np
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    out = sys.stdout
    sys.stdout = sys.stderr                     # library messages must not pollute the protocol
    try:
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    except TypeError:                           # version without the t3_model parameter
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    print(json.dumps({"ok": True, "ready": True, "sr": model.sr}), file=out, flush=True)
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            torch.manual_seed(int(r.get("graine", 7)))
            y = model.generate(r["texte"], language_id="en", audio_prompt_path=r["reference"],
                               exaggeration=float(r.get("expressivite", 0.6)), cfg_weight=float(r.get("cfg", 0.5)))
            x = y.squeeze().cpu().numpy().astype(np.float32)
            with wave.open(r["destination"], "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(model.sr)
                w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
            print(json.dumps({"ok": True, "sr": model.sr}), file=out, flush=True)
        except Exception as exc:                # noqa: BLE001 — sent back to the renderer, which stops
            print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"[:500]}), file=out, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
