# Notice: gate signing key exposed, 12 Dec 2026

**Key:** `rg-hook-gate-2026-11-21`, Ed25519.
- Public key: `c161386c63d2f55f0a32be329fb603507b1dbec9661925041a10c0f39830912a`
- Fingerprint (the pin): `sha256:76973bc0c74a34c57d02cc70abb095d63ba0d9ae70b96499359f5d799c4a6fab`

**Exposure time:** 2026-12-12 **10:30:40 UTC**.

**What happened.** An operator error during maintenance printed the key's private seed into an AI assistant session. The seed reached that session's transcript, which is stored on our machine and with the model provider. It was not published anywhere else, and we have no sign of misuse. We treat the key as compromised from the exposure time.

## What still holds

The gate's records are hash-chained, and its batch heads are anchored on Bitcoin. A record is protected by an anchor stamped **before** the exposure if the record lies on the chain that ends at that anchored head. Signatures do not matter for this.

| | Chain position | Anchored head | Stamped (UTC) | Bitcoin block |
|---|---|---|---|---|
| Evidence pack 2026-12-10, whole bundle (records 1–30,476, including the signed-only tail 30,431–30,476) | ≤ 30,476 | head #30,568 (`sha256:a3c3c003…a526e6`) | 2026-12-10 17:36:00 | **979,583** |
| Last head anchored before the exposure | ≤ 33,377 | head #33,377 (`sha256:47e01f99…488d16`) | 2026-12-12 10:24:00 | **979,802** |

**The pack's signed-only tail is checkable from public data.** Batch-001082 (head #30,568) spans records 30,430–30,567, while the pack ends at 30,476. `inclusion-30431-30476.json` holds RFC 9162 inclusion proofs for the 46 tail records (30,431–30,476) against that batch's root. `verify_tail_inclusion.py` (standard library only) recomputes each leaf from the pack's own `bundle.json`, checks every proof against the root inside `head-30568.json`, and checks that file is the canonical record #30,568:

```
python3 verify_tail_inclusion.py <pack>/bundle.json head-30568.json inclusion-30431-30476.json
```

We ran it: 46/46, and a proof with one changed byte is rejected. (Added at Tiago Pinto's request: with only the pack public, the tail's link to head #30,568 could not be checked.)

Both heads and their OpenTimestamps proofs are in this folder (`head-30568.json`, `head-33377.json`, `.ots`). Each `head-<N>.json` is record #N's canonical bytes, so its SHA-256 equals that record's digest. Check them with `ots verify head-<N>.json.ots`, or with [`tools/verify_ots_bitcoin.py`](../../tools/verify_ots_bitcoin.py) (we ran it: 2/2 verified, 0 mismatches).

## What to distrust

- **Records #33,378 to #33,392** were signed before the exposure (the last at 10:30:40.319 UTC), but first anchored afterwards: head #33,404, block 979,804. Treat them as chain-protected only.
- **From 10:30:40 UTC on, a signature by this key proves nothing by itself.** A record signed by this key after the exposure counts only if it lies on the chain published by us and is covered by our anchored heads. A record or chain that doesn't link to them is not ours.
- This holds until the rotation below.

## Rotation

This week the gate moves to a new key with a **signed rotation record** in the same chain:
- it is signed by both the old and the new key, and stamped on Bitcoin;
- the old key is then valid only for records up to the rotation's sequence on this chain.

We will add the rotation's sequence, the new fingerprint and its anchor to this notice. Verifiers who pinned the old fingerprint will receive the new one through the same private channel.

*Published by Vértice Criativo. This notice is itself stamped with OpenTimestamps (`NOTICE.md.ots`).*
