#!/usr/bin/env python3
"""Check that the 2026-12-10 pack's signed-only tail (records 30431-30476) is in batch-001082,
whose head (#30568) is anchored on Bitcoin (head-30568.json + .ots in this folder).

usage: python3 verify_tail_inclusion.py <bundle.json from the 2026-12-10 pack> head-30568.json inclusion-30431-30476.json

Standard library only. For each record it recomputes leaf = SHA-256(0x00 || JCS(record)) from the
pack's own bytes, checks the RFC 9162 inclusion proof against the root inside head-30568.json, and checks
that head-30568.json is the canonical form of record #30568 (so its SHA-256 is what the .ots stamps).
"""
import hashlib, json, sys

def jcs(v):
    if v is None: return "null"
    if v is True: return "true"
    if v is False: return "false"
    if isinstance(v, int):
        if abs(v) > 2**53 - 1: raise ValueError("unsafe integer")
        return str(v)
    if isinstance(v, float): raise ValueError("float")
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return "[" + ",".join(jcs(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + jcs(v[k])
                              for k in sorted(v, key=lambda k: k.encode("utf-16-be"))) + "}"
    raise TypeError(type(v))

H = lambda b: hashlib.sha256(b).digest()
node = lambda l, r: H(b"\x01" + l + r)
hx = lambda s: bytes.fromhex(s.split(":", 1)[1])

def verify(index, size, leaf, proof, root):  # RFC 9162 section 2.1.3.2
    if index >= size: return False
    fn, sn, r = index, size - 1, leaf
    for p in proof:
        if sn == 0: return False
        if fn & 1 or fn == sn:
            r = node(p, r)
            if not fn & 1:
                while True:
                    fn >>= 1; sn >>= 1
                    if fn & 1 or fn == 0: break
        else:
            r = node(r, p)
        fn >>= 1; sn >>= 1
    return sn == 0 and r == root

def main():
    bundle, headf, proofsf = sys.argv[1:4]
    raw = open(headf, "rb").read(); head = json.loads(raw)
    assert raw.decode() == jcs(head), "head-30568.json is not canonical JCS"
    hd = head["head"]; root = hx(hd["root"])
    P = json.load(open(proofsf))
    assert P["root"] == hd["root"] and P["treeSize"] == hd["treeSize"] and P["headSequence"] == head["sequence"]
    b = json.load(open(bundle))
    recs = {}
    for e in b.get("chain") or b.get("receipts") or b.get("records") or []:
        r = e.get("record", e); recs[r["sequence"]] = r
    ok = 0
    for p in P["proofs"]:
        s = p["sequence"]; r = recs[s]
        leaf = H(b"\x00" + jcs(r).encode())
        assert "sha256:" + leaf.hex() == p["leafHash"], f"#{s}: leaf differs from the pack's record"
        assert p["leafIndex"] == s - hd["firstSeq"]
        assert verify(p["leafIndex"], hd["treeSize"], leaf, [hx(x) for x in p["auditPath"]], root), f"#{s}: proof fails"
        ok += 1
    print(f"{ok}/{len(P['proofs'])} pack records (#{P['proofs'][0]['sequence']}-#{P['proofs'][-1]['sequence']}) are in "
          f"{hd['batchId']} (root {hd['root']}); head #{head['sequence']} sha256 {H(raw).hex()} — check its .ots with `ots verify`.")

if __name__ == "__main__": main()
