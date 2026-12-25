S · E2 · [INFRA] + A · E2 · [PHYS]

# ASTRA_R5 | Front 86 final certification | 2026-12-25 UTC

**I certify `bundle_p2_v5` for the two narrow findings.** Both [R4 failures](ASTRA_R4_FRONT86_AUDIT.md) are closed. The evidence remains internal.

## Custody and pinned runs

Before execution I matched the [manifest](bundle_p2_v5/SHA256SUMS.txt) to the external SHA-256 `8e47a0277851f79cbad8ef4880ba213b1d615bb7d99ed49f6593d70f731600cb`. **27/27 payloads, 28 files, 16,080,107 bytes.** Zero missing, extra, duplicate or case-colliding paths and zero reparse points. 4/4 narratives matched their parent copies byte for byte. All 12 CSVs passed header and width checks. All six JSONs had unique, trimmed, nonempty keys and finite numbers.

**19/19** files matched both v3 and v4 byte for byte, covering eight input CSVs, three non-provenance JSONs, four output CSVs and four native PNGs. The v5 results summary differs from v4 only in `release_version`. The R1 to R4 seals matched, with 17/17, 27/27, 27/27 and 27/27 verified payloads. R1 retained its documented unlisted 119,607-byte bytecode file. Postflight confirmed unchanged hashes, sizes and modification times for all 139 files across five bundles, four adjacent narratives and four previous audits.

I ran `python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 <pin>` with the digest above and `OPENBLAS_NUM_THREADS=1` under CPython 3.12.0, NumPy 2.3.5, Matplotlib 3.10.8 and Pillow 12.0.0. Each copy had its own parent narratives, temp directory and empty Matplotlib cache. An inherited Python audit hook blocked all 36 deliberate socket probes, one per process, with no other socket events.

| Run | UTC start | UTC exit | Seconds | rc | Stderr | Cold 1 | Cold 2 | Reused 1 | T1-T16 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | 07:18:24.375 | 07:21:27.907 | 183.530 | 0 | 0 B | 9/9 | 9/9 | 9/9 | 16/16 |
| B | 07:21:28.386 | 07:24:29.051 | 180.664 | 0 | 0 B | 9/9 | 9/9 | 9/9 | 16/16 |

Both live summaries and 132/132 headlines passed. I compared **54/54 generated files** directly with sealed bytes before deletion. Both stdout streams had SHA-256 `edf92d41e771eb5fa294b7c50e9fc1968ac125a1b8889f72dc26c355a8de687b`.

## Independent reseals

I rebuilt 11 manifests in fresh copies and omitted the pin. I applied each headline change to `headline_metrics` in both `VERDICT.json` copies. Every verifier passed manifest and parent checks first. All **14 CLI invocations exited 1 before science replay**. Call and file traces showed zero child launches and zero output writes. The standalone generator stopped at [input validation](bundle_p2_v5/reproduce_all.py#L2168) before creating its destination.

| Mutation | Verifier rc | Generator rc | Observed reason |
|---|---:|---:|---|
| T16 exact R4 `""` wrapper around the extra solver claim | 1 | n/a | Illegal empty key in 0.296 s, before CSV validation |
| T16 whitespace-only and padded keys | 1 each | n/a | Strict key rejection |
| T16 `a.b` and the literal dotted solver path | 1 each | n/a | Distinct unlisted one-element tuples |
| T12 assign 82 `-04284966566` in both tables | 1 | 1 | Noncanonical decimal |
| T12 assign 82 `-4284966566` in both tables | 1 | 1 | Numeric ID already held by 73 |
| T13 duplicate comparator `source_id`, first ID of 73 set to 82's | 1 | 1 | Duplicate header before dictionary parsing |
| T14 `fixed u=0.02` and `global residual = 1.6e-7` | 1 | n/a | Contradicts derived solver description |
| T15 replace bulk-swap `false` with `0` | 1 | n/a | Integer versus Boolean |
| T11 flip W4 sign | 1 | n/a | +0.074083 versus -0.074083 mag |

In memory, the [tuple map](bundle_p2_v5/verify_offline.py#L538) preserved 133 leaves in the R4 case. At each of 132 paths I separately tested an empty wrapper, dotted alias, deletion, changed type and changed value. All five sweeps rejected 132/132.

**Test coverage.** [REPORT.md](bundle_p2_v5/REPORT.md#L162) and [RED_TEAM_AUDIT.md](bundle_p2_v5/RED_TEAM_AUDIT.md#L46) overstate [T12](bundle_p2_v5/verify_offline.py#L1179). For the canonical duplicate T12 calls the verifier function directly and launches the generator CLI. I independently confirmed the missing verifier CLI result. This documentation issue does not affect certification.

## Independent Scale v1.0 ruling

**Primary S · E2 · [INFRA].** From the frozen tables I recovered opposing early-minus-late W3 fit and All-Sky quality count differences in 124/330 selected pairs and 292/652 holdout pairs. My two-band NEATM calculation favored reversing 391/980 separated pairs, moving eta z from -1.432 to -7.930 across 1,435. Count and model agreed in 443/486 holdout cases, yet 22/261 count-agreement controls favored reversal. Like [Stripe 82](../../../DISCOVERY_CLASSIFICATION_SCALE.md#L117), this changes archive use. Verify or quarantine ambiguous NASA/IPAC IRSA NEOWISE V2.0 paired dates. Reject bulk swaps. Original fit-member lists could overturn the interpretation. Native PDS attribution and production cause remain unresolved.

**Secondary A · E2 · [PHYS].** I checked both geometry signs for all 1,613 objects and independently regressed WISE All-Sky side differences on Gaia DR4 spin with geometry controls and HC1 errors. Afternoon minus morning was W3 -0.09719 ± 0.00358, W4 -0.07408 ± 0.00318 and W3-W4 -0.02311 ± 0.00216 mag. Excluding the archive audit sample left 814 pairs with W3 z = -13.60 and W4 z = -11.96. On 154 matched objects W1 z was -0.36 versus W3 -12.08 and W4 -11.63. Like [anchor #1472](../../../DISCOVERY_CLASSIFICATION_SCALE.md#L113), the brighter, bluer afternoon merits study as a measured variation. A matched calibration removing the spin interaction would challenge it. Thermal inertia and orbital drift remain outside certification.

VERDICT: ASTRA_CERTIFIED_P2_EUREKA
