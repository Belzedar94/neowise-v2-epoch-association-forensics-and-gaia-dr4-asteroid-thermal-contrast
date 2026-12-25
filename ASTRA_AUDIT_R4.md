S · E2 · [INFRA] + A · E2 · [PHYS]

# ASTRA_R4 | Front 86 final certification audit | 2026-12-25 UTC

**Certification withheld.** Both narrow findings stand. The pinned release reproduces and the verifier rejects every named R2 and R3 mutation. The [closed headline schema requirement](ASTRA_R3_FRONT86_AUDIT.md#L293) still fails. The verifier reported **132/132** for a locally resealed verdict containing **133 leaves**. The extra leaf is absent from the trusted release.

## Decisive counterexample

In both `VERDICT.json` copies I inserted this LF-terminated line immediately inside `"headline_metrics": {`. All original fields remained intact.

```text
    "": {"tpm_and_yarkovsky_illustrative_diagnostic_not_e2": {"solver": "fixed u=0.02 and global residual = 1.6e-7"}},
```

The local manifest SHA-256 was `38880d29e93716651f323024e9681450bead9f4138651204a88da6e3d5d6e0db`. The unpinned verifier passed parent sync, live parity, 27/27 byte comparisons and T1-T15 in 145.641 s with **rc 0, empty stderr**. The original pin rejected this manifest with rc 1. Neither program nor any sealed science output changed.

[Line 506](bundle_p2_v4/verify_offline.py#L506) loses the empty first key. [Lines 773-791](bundle_p2_v4/verify_offline.py#L773) merge the two solver paths in a set and read only the original value. All JSON keys are unique. In separate function tests the same construction hid an extra string at each of 132 paths. **Reject empty keys and compare complete paths as sequences of object keys and array indices.** My independent path check caught all 132 additions. Include this unpinned CLI regression in the successor and require rejection before replay.

## Custody and pinned execution

[Manifest](bundle_p2_v4/SHA256SUMS.txt) SHA-256 matched the external pin `a2e621bce6ca930c75247c0b5ff712a1266c2ef8d50dc29270d5678552c440fd` before execution.

* **27/27 payloads, 28 files, 16,061,627 bytes.** Zero missing, extra, duplicate or case-colliding paths and zero reparse points. 4/4 narratives match their parent copies. All 12 CSVs have unique headings and uniform widths. All six JSON files have unique keys and finite numbers.
* Direct comparison with v3 matched 8/8 input CSVs, 3/3 non-provenance input JSONs, 4/4 output CSVs and 4/4 native PNGs byte for byte. Summary changes are confined to version and solver metadata.
* [Prior seals](ASTRA_R3_FRONT86_AUDIT.md#L31) matched R1, R2 and R3 with 17/17, 27/27 and 27/27 payloads. The only extra was R1's documented 119,607-byte bytecode file. Postflight found unchanged hashes, sizes and modification times for all 110 files across the four bundles, adjacent narratives and previous audits.

I ran `python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 <pin>` with the digest above, `OPENBLAS_NUM_THREADS=1`, CPython 3.12.0, NumPy 2.3.5, Matplotlib 3.10.8 and Pillow 12.0.0. Each fresh copy had its own parent files, temp directory and empty Matplotlib cache. A Python socket audit hook blocked 28/28 deliberate probes, one per process, with no other socket events.

| Run and UTC start | Seconds | rc | Stderr bytes | Empty 1 | Empty 2 | Reused 1 | Probes |
|---|---:|---:|---:|---:|---:|---:|---:|
| A 06:16:34.564 | 140.422 | 0 | 0 | 9/9 | 9/9 | 9/9 | 15/15 |
| B 06:18:55.202 | 145.484 | 0 | 0 | 9/9 | 9/9 | 9/9 | 15/15 |

A exited at 06:18:54.979 UTC. I verified 54/54 regenerated files byte for byte before cleanup. T1-T15 passed individually in each run. Both stdout streams hashed to `a1756f0c5fe9c70c9f4d218da0d69ef9499fef388d9924637ea2c0d74c772290`.

## Independent negative controls

I repeated [R3 Section 1.4](ASTRA_R3_FRONT86_AUDIT.md#L75) in disposable copies under `D:/tmp_astra_front86_r4/` with independent reseals and synchronized narratives. Every unpinned verifier test below passed manifest and parent checks, then exited 1 before science replay.

| Mutation | Observed rejection |
|---|---|
| In `gaia_dh_spin_agreement.csv` alone, append `source_id` with original IDs. Set the first ID of 73 to that of 82 | `verify_offline.py` and `reproduce_all.py` both exited 1 on duplicate `source_id` before `DictReader` or science replay. All 11,620 rows had eight fields. Only 73 conflicted. |
| Change the original `.solver` to `fixed u=0.02` and `global residual = 1.6e-7` | Solver mismatch against the derived exact-zero and residual bound. |
| Set `bulk_automated_swapping_recommended` to integer `0` | Explicit type mismatch against Boolean `false`. |
| Add `headline_metrics.new_claim` as a string | Unlisted path. |
| Flip `within_object_wise_gaia_dr4.dw4_mag` | +0.074083 versus -0.074083 mag, tolerance 0.000001. |
| Give 82 the ID `-04284966566` in both tables | Noncanonical decimal. The canonical collision also failed on numeric reuse. |

Both programs rejected duplicate, missing or untrimmed headings and ragged rows in each Gaia input. Cross-table and cross-side ID disagreements failed verification. **Correct [REPORT.md line 35](bundle_p2_v4/REPORT.md#L35).** On the same leading-zero reseal the [standalone generator](bundle_p2_v4/reproduce_all.py#L2075) returned 0, empty stderr and 9/9 identical outputs. Attribute numeric bijection enforcement to the verifier or implement it in both.

I matched 132 distinct declared paths to 94 floats, 25 integers, 12 strings and one Boolean. Value, deletion and type sweeps each rejected 132/132. All 147 ordinary extra leaves across 21 containers failed, including 21 strings. Nine structured solver perturbations failed. The fine and coarse grids recorded 40 and 20 dark-ring evaluations with zero temperature and residual. Global residual maxima are 9.798e-13 and 8.832e-13.

## Precision and independent Scale v1.0 ruling

The [provenance recipe](bundle_p2_v4/data/upstream_provenance_manifest.json#L36) and [report](bundle_p2_v4/REPORT.md#L36) agree. I used [frame midpoint](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec2_4j.html) UTC MJD minus 51544.5 without a TT offset, J2000 obliquity 23.4392911 degrees, both solar longitude harmonics and radius `1.00014 - 0.01671 cos(g)` AU. From the hash-verified WISE and Gaia caches I matched 360,239 clean frames. Averaging and renormalizing their unit vectors recovered **33,228/33,228 epoch keys and counts** with **199,368/199,368 components** identical at six decimals. Maximum component error was 4.99995e-7. Adding 66.184 s changed rounded components in 33,028 epochs. All 1,613 primary geometry signs agree. Maximum primary phase discrepancy was 0.053924 degrees. All 13 above 0.055 degrees were outside that sample.

**Primary S · E2 · [INFRA].** I recovered all 20,304 visit count entries. Early-minus-late W3 fit counts and All-Sky quality counts had opposite signs for 124/330 selected pairs and 292/652 in the holdout. My two-band calculation favored reversing 391/980 separated pairs, moving eta z from -1.432 to -7.930 over all 1,435. Count and model preferences agreed in 443/486 holdout cases, yet the model favored reversal in 22/261 count-agreement controls. As with [anchor #1450](../../../DISCOVERY_CLASSIFICATION_SCALE.md#L117), this changes how users should handle a shared archive. Verify or quarantine ambiguous [NASA/IPAC IRSA NEOWISE V2.0](https://irsa.ipac.caltech.edu/data/WISE/NEOWISE_SB/gator_docs/neowisesbprop_colDescriptions.html) paired dates. Reject bulk swaps. Actual fit-member lists reproducing the published dates and count patterns could overturn the interpretation. Native PDS attribution and production cause remain open.

**Secondary A · E2 · [PHYS].** For 1,613 objects I signed WISE All-Sky differences by Gaia DR4 spin. My paired regression with HC1 errors recovered W3 -0.09719 +/- 0.00358, W4 -0.07408 +/- 0.00318 and W3-W4 -0.02311 +/- 0.00216 mag. On 154 matched objects W1 z was -0.36 versus W3 -12.08 and W4 -11.63. The brighter, bluer afternoon merits a standalone measurement, like the variation in [anchor #1472](../../../DISCOVERY_CLASSIFICATION_SCALE.md#L113). A matched calibration removing the spin interaction would challenge it. Thermal inertia and orbital drift remain outside the claim. Both E2 grades remain internal pending external validation.

VERDICT: ASTRA_NEEDS_FIX
