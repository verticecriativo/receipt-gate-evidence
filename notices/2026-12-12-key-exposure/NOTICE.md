# Notice: gate signing key exposed, 12 Dec 2026

**Key:** `rg-hook-gate-2026-11-21`, Ed25519.
- Public key: `c161386c63d2f55f0a32be329fb603507b1dbec9661925041a10c0f39830912a`
- Fingerprint (the pin): `sha256:76973bc0c74a34c57d02cc70abb095d63ba0d9ae70b96499359f5d799c4a6fab`

**Exposure time:** 2026-12-12 **10:30:40 UTC**.

**What happened.** An operator error during maintenance printed the key's private seed into an AI assistant session. The seed reached that session's transcript, which is stored on our machine and with the model provider. It was not published anywhere else, and we have no sign of misuse. We treat the key as compromised from the exposure time.

## What still holds

The gate's records are hash-chained, and its batch heads are anchored on Bitcoin. A record is protected by an anchor stamped **before** the exposure if the record lies on the chain that ends at that anchored head. Signatures do not matter for this.

| | Chain position | Anchored head | Sent to the OTS calendars (UTC) | Bitcoin block (block time, UTC) |
|---|---|---|---|---|
| Evidence pack 2026-12-10, whole bundle (records 1–30,476, including the signed-only tail 30,431–30,476) | ≤ 30,476 | head #30,568 (`sha256:a3c3c003…a526e6`) | 2026-12-10 17:36:00 | **979,583** (2026-12-10 18:11:57) |
| Last head that holds on Bitcoin alone (block at least 2 h before the exposure) | ≤ 33,207 | head #33,207 (`sha256:314c7632…1d415`) | 2026-12-12 07:27:52 | **979,782** (07:43:47) |
| Last head sent to the calendars before the exposure: **the old key's cutoff** | ≤ 33,377 | head #33,377 (`sha256:47e01f99…488d16`) | 2026-12-12 10:24:00 | **979,802** (**10:38:48**, 8 min *after* the exposure) |

**Correction (13 Dec 2026).** The first version of this notice listed head #33,377 as "stamped 10:24:00" and called it anchored before the exposure. 10:24:00 is when the head was **sent to the OpenTimestamps calendars**. That time is the calendars' word; Bitcoin does not prove it. Bitcoin proves only that the head existed before block 979,802, whose block time is 10:38:48, 8 minutes after the exposure. Bitcoin block times are themselves only good to about two hours. So:
- **Up to #33,207**, precedence holds on Bitcoin alone (block 979,782 at 07:43:47, 2 h 47 min before the exposure).
- **#33,208 to #33,377** rely on the calendars' timing (four independent calendars received head #33,377 at 10:24) plus the chain.

We found this while checking the cutoff that Tiago Pinto proposed from this notice. The error was ours. Head #33,207 and its OpenTimestamps proof are now in this folder too (`head-33207.json`, `.ots`).

**The pack's signed-only tail is checkable from public data.** Batch-001082 (head #30,568) spans records 30,430–30,567, while the pack ends at 30,476. `inclusion-30431-30476.json` holds RFC 9162 inclusion proofs for the 46 tail records (30,431–30,476) against that batch's root. `verify_tail_inclusion.py` (standard library only) recomputes each leaf from the pack's own `bundle.json`, checks every proof against the root inside `head-30568.json`, and checks that file is the canonical record #30,568:

```
python3 verify_tail_inclusion.py <pack>/bundle.json head-30568.json inclusion-30431-30476.json
```

We ran it: 46/46, and a proof with one changed byte is rejected. (Added at Tiago Pinto's request: with only the pack public, the tail's link to head #30,568 could not be checked.)

The three heads and their OpenTimestamps proofs are in this folder (`head-30568.json`, `head-33207.json`, `head-33377.json`, `.ots`). Each `head-<N>.json` is record #N's canonical bytes, so its SHA-256 equals that record's digest. Check them with `ots verify head-<N>.json.ots`, or with [`tools/verify_ots_bitcoin.py`](../../tools/verify_ots_bitcoin.py). We ran it on the first two (2/2 verified, 0 mismatches). On 13 Dec we replayed all three proofs ourselves: each reaches the real Merkle root of its block (979,583, 979,782 and 979,802), and we read the block times from the blocks.

## What to distrust

- **From 10:30:40 UTC on, a signature by the old key proves nothing by itself.** The rotation below makes this precise: the old key's own signature counts only up to **#33,377**.
- **Records #33,378 to #35,708** were signed by the old key after its cutoff (#33,378 to #33,392 before the exposure, the rest after it, until the rotation). They count only because the new key vouches for them, below.
- Any record signed by the old key **after #35,708**, or on a chain that does not end in the rotation record below, is not ours.

## Rotation (done 13 Dec 2026)

The gate moved to a new key with a **signed rotation record** in the same chain. Nothing already signed was changed, and the gate ID stays `rg-hook-gate:76973bc0c74a`.

| | |
|---|---|
| Rotation record | **#35,709**, 2026-12-13 14:27:51 UTC, `sha256:8d107ef8…716d49` (in this folder: `rotation-35709.json`) |
| New key | `rg-hook-gate-2026-12-13`, fingerprint (the new pin) **`sha256:9115f43529f27067b89642c4e47c1acf101251437763b6f4ad8923e32b156aac`** |
| Old key valid up to | **#33,377**, the last head sent to the calendars before the exposure (table above); the cutoff head's digest is in the record |
| Gap | **#33,378–#35,708**: vouched for by a statement **signed by the new key** over the chain head `sha256:055d827c…e99c4a0d`, which is the digest of #35,708 |
| Bitcoin | the rotation's batch (batch-001274, head #35,710, signed by the new key) was stamped at 14:27:54 (anchor receipt #35,711); confirmation pending |

How the rule works (spec v0.4 §1.3; the gate's verify pages and exports apply it):
- An old-key signature counts for records up to #33,377.
- Records #33,378 to #35,708 count only through the new key's statement, and only if they lie on the chain that ends in the rotation record.
- **The rotation record is signed by the new key.** It also carries a signature by the old key, but that is **continuity only, not proof**: anyone holding the leaked seed could make one. What makes the new key ours is this anchored record, plus the new fingerprint delivered through a separate channel to everyone who pinned the old one (Tiago Pinto's suggestion).

To check the record yourself, verify `rotation-35709.json` (an envelope `{record, signature}`, Ed25519 over the JCS bytes of `record`) against the new key's public key, `newPublicKeyHex` in the record, whose SHA-256 is the new pin above.

**The old key's continuity signature** (`record.continuity`, continuity only) is Ed25519 by the old public key `c161386c…912a` over the JCS bytes of this **handover** object, built from the record:

```
{ "gateId", "oldFingerprint", "newFingerprint", "newPublicKeyHex", "cutoff",
  "rotationPreviousRecordDigest" }
```

`rotationPreviousRecordDigest` is the record's `previousRecordDigest`; the other five are copied from the record as they are. For #35,709 that is 671 bytes, and the signature verifies; changing the cutoff to 33,378 makes it fail. The record itself does not name these fields (Fede pointed this out, 13 Dec); future rotation records will.

*Published by Vértice Criativo. This notice is itself stamped with OpenTimestamps (`NOTICE.md.ots`).*

**Versions.** Each version is kept with the stamp that matches it:
- **This version** (13 Dec, later) adds the handover definition. Stamped as `NOTICE.md.ots`.
- **`NOTICE-v2.md`** (13 Dec, commit `ec592c2`): the cutoff correction and the rotation. Stamp `NOTICE-v2.md.ots`.
- **`NOTICE-v1.md`** (12 Dec, 13:00 UTC): the first notice. Original stamp `NOTICE-v1.md.ots`.
- An edit at 14:07 UTC on 12 Dec added the pack-tail paragraph but was not re-stamped; it is in this repository's history (commit `9447f1b`).
