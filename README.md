# Receipt Gate evidence packs

Public evidence packs exported from Vértice Criativo's own Receipt Gate, the gate that checks and receipts every action our AI agents take on our machine. Each pack is published as a release, so anyone can recompute its numbers instead of trusting them.

> **Notice, 12 Dec 2026: the gate signing key was exposed at 10:30:40 UTC** (operator error). Everything in the 2026-12-10 pack is covered by a Bitcoin anchor stamped before the exposure, and the key will be rotated this week. Details, chain positions and proofs: [notices/2026-12-12-key-exposure](notices/2026-12-12-key-exposure/NOTICE.md).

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

### 2026-12-10: what the numbers contain (read this first)

Recounted by us from the signed records in scope (25,148 records, sequences 1–30,231):

| | Count |
|---|---|
| Agent actions checked | **10,379** |
| Allowed under normal policy | **9,277** |
| Allowed as **maintenance overrides** | **1,038** (10.0% of checked) |
| Refused before they ran | **64** |

- **Maintenance overrides.** While the gate's owner had maintenance mode on, self-protection was paused, and the gate still signed every action with the reason it *would* have refused (mostly "shell command touches the gate"). 1,036 come from one Claude Code session (`a582bfd880ec…`), our own agent working on the gate during maintenance windows the owner opened; 2 come from a Gemini CLI session (`55abbb2c6e70…`). They are allowed, not passed: "10,315 allowed" in earlier summaries includes them.
- **Fail-open gaps.** 13 gap-report records log 24 fail-open events (the agent hook could not reach the gate and the default is fail-open), all on the unattested session `a582bfd880ec…`. All 41 session attestations report `gapEvents = 0`.
- **Late receipts.** 81 late-receipts records in scope (83 across the whole bundle, including the anchoring tail after the period).

- **Bitcoin anchoring, checked.** All **1,107 / 1,107** OpenTimestamps proofs in `anchors/` commit to the exact bytes of their `head-<N>.json`, and each one reaches a real Bitcoin block whose Merkle root matches: **0 mismatches**, blocks 976,918–979,583 (21 Nov – 10 Dec 2026). Checked by us on 11 Dec 2026 with [`tools/verify_ots_bitcoin.py`](tools/verify_ots_bitcoin.py) against block data from mempool.space and blockstream.info.

**Independent recompute.** Federico Blanco Sánchez-Llanos (invinoveritas) recomputed the pack from scratch in Python outside `verify.html`: 30,476/30,476 Ed25519 signatures, the hash chain, 926 Merkle batch roots, 25,148 RFC 9162 inclusion proofs, policies and attestations, all valid; logged as entry #535 on invinoveritas.dev/ledger. The maintenance-override and fail-open breakdown above came out of his read of the chain. His stated scope left out the Bitcoin check of the .ots proofs and the sealed plaintext; the first is now covered above, the second stays sealed by design.

The 2026-12-10 pack is the period behind the figures in our Receipt Gate update video of 10 Dec 2026 (30,234 signatures valid at the screenshot; the pack runs on to the anchor that covers the period's last receipt).

## Independent verifications

- **2026-12-10 pack, verified 11 Dec 2026 by Tiago Pinto ([@CryptoGeekPT](https://github.com/CryptoGeekPT)):** [record at commit ee6eb39](https://github.com/CryptoGeekPT/independent-runs/tree/ee6eb39cc555e47f2fbdeba0fa8fde79aa18b29e/runs/2026-12-11-receipt-gate-evidence-verification). An independent verification with limited scope: his own code, none of ours, reproducing byte for byte. It covers 30,476 record signatures, the hash chain, 25,148 inclusion proofs and all 1,107 anchors, checked against his own Bitcoin node, with the key fingerprint compared over a separate channel. Attestations and policies are out of its scope. It is not an audit or a certification.
