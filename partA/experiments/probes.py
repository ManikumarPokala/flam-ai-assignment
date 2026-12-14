"""Synthetic unit probes only. No probe enters an evaluation set."""
import json
from pathlib import Path
from unicodedata import normalize

import tiktoken

enc = tiktoken.get_encoding("gpt2")
out = {}
for sample in ("a b", "a  b", "a\tb", "a\u00a0b"):
    out[sample] = dict(tokens=len(enc.encode(sample)), literal=len(sample.split(" ")),
                       whitespace=len(sample.split()))
for sample in ("é", "e\u0301"):
    nfc = normalize("NFC", sample)
    out[sample] = dict(raw_ids=enc.encode(sample), nfc_ids=enc.encode(nfc))
result = json.dumps(out, indent=2)
(Path(__file__).resolve().parents[1]/"results/probes.json").write_text(result+"\n")
print(out)
