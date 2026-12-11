# Receipt Gate evidence packs

Public evidence packs exported from Vértice Criativo's own Receipt Gate, the gate that checks and receipts every action our AI agents take on our machine. Each pack is published as a release, so anyone can recompute its numbers instead of trusting them.

## What a pack contains

- `bundle.json`: the signed records for the period (Ed25519, hash-linked). Tool inputs and conversation are **sealed**: they appear only as commitments (hashes), never in plain text.
- `verify.html`: an offline verifier. Open it in a browser and choose `bundle.json`. It checks every signature against the gate's key fingerprint, the hash chain, every session attestation and every policy fingerprint, and recounts the totals from the signed records.
- `anchors/`: OpenTimestamps proofs of chain heads. `ots verify anchors/head-<N>.json.ots` checks one against Bitcoin. Each `head-<N>.json` is receipt #N's canonical bytes, so its sha256 equals that receipt's record digest.

**Get the gate key fingerprint (the pin) from us through another channel** and compare it with the one in the pack's README. A pack cannot vouch for its own key.

**Coverage:** only actions that passed through the agents' hooks and tool connections. Each session attestation states what it did not cover.

## Packs

| Release | Period | Actions checked | Refused | Signed records | Agents |
|---|---|---|---|---|---|
| [2026-12-10](../../releases/tag/2026-12-10) | first receipt (21 Nov 2026) → 10 Dec 2026 15:41:59 UTC | 10,379 | 64 | 30,476 | 8 |

The 2026-12-10 pack is the period behind the figures in our Receipt Gate update video of 10 Dec 2026 (30,234 signatures valid at the screenshot; the pack runs on to the anchor that covers the period's last receipt).
