#!/usr/bin/env python3
"""Check every OpenTimestamps proof in a Receipt Gate evidence pack against Bitcoin.

For each anchors/head-<N>.json.ots: (1) the proof commits to sha256 of head-<N>.json (that receipt's canonical
bytes); (2) replaying the proof reaches a Bitcoin block whose real Merkle root equals the proof's result. Block
data comes from public explorers (mempool.space, then blockstream.info). Needs: pip install opentimestamps.

usage: python3 verify_ots_bitcoin.py <unzipped-pack-folder>
"""
import sys, os, glob, hashlib, json, time, urllib.request
from opentimestamps.core.timestamp import DetachedTimestampFile
from opentimestamps.core.serialize import StreamDeserializationContext
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation

cache = {}
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ots-verify"}), timeout=25).read().decode()
def merkle_root(h):
    if h in cache: return cache[h]
    for base in ("https://mempool.space/api", "https://blockstream.info/api"):
        for a in range(5):
            try:
                blk = json.loads(get(f"{base}/block/{get(f'{base}/block-height/{h}').strip()}"))
                cache[h] = blk["merkle_root"]; time.sleep(0.4); return cache[h]
            except Exception: time.sleep(3 + a * 4)
    raise RuntimeError(f"block {h} unavailable on both explorers")

D = sys.argv[1]; r = {"proofs": 0, "file_digest_match": 0, "bitcoin_verified": 0, "mismatch": 0, "errors": 0}; heights = set()
for ots in sorted(glob.glob(os.path.join(D, "anchors", "head-*.json.ots"))):
    r["proofs"] += 1
    d = DetachedTimestampFile.deserialize(StreamDeserializationContext(open(ots, "rb")))
    if d.file_digest != hashlib.sha256(open(ots[:-4], "rb").read()).digest(): r["mismatch"] += 1; continue
    r["file_digest_match"] += 1
    try:
        hit = next((a.height for m, a in d.timestamp.all_attestations()
                    if isinstance(a, BitcoinBlockHeaderAttestation) and m[::-1].hex() == merkle_root(a.height)), None)
        if hit is None: r["mismatch"] += 1
        else: r["bitcoin_verified"] += 1; heights.add(hit)
    except Exception: r["errors"] += 1
r["distinct_blocks"] = len(heights)
print(json.dumps(r, indent=1))
