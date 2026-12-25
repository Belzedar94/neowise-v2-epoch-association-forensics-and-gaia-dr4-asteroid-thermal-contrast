S · E2 · [INFRA] + A · E2 · [PHYS]

# ASTRA_R3 final certification audit of Front 86

**I withhold release certification. Both narrow E2 findings survive.** The pinned v3 bytes reproduce. Both exact R2 counterexamples now fail for the right reason. The unpinned verifier accepted two additional locally resealed copies. One included conflicting Gaia ID columns. The other reported a false solver residual in the headline block. The external pin rejected both. I found neither corruption in the supplied release.

The primary result changes how users should handle ambiguous paired IRSA NEOWISE V2.0 dates. The secondary result is a brighter, bluer afternoon in spin-signed WISE measurements. I endorse the quarantine warning and the population measurement. I withhold endorsement of a corrected catalog, a calibrated thermal inertia or a measured drift.

| R2 Section 7 requirement | R3 disposition |
|---|---|
| 1. Custody and full verdict verification | Pin, inventory, narrative parity, both cold runs, all permanent probes and the two exact R2 mutations pass. The stronger fail-closed claim fails on the two additional tests in Section 1.4. |
| 2. Truth labels and archive scope | Pass. Independent reclassification confirms 22/261 contrary preferences among the count-agreement controls. |
| 3. Population, controls, provenance and solver norm | Pass for the reported measurements. The comparator reproduces exactly. I quantify the residual ephemeris ambiguity in Section 3.1. |
| 4. Graphics and release records | All requested graphical edits pass. Both older seals survive. Section 1.4 documents the outstanding release checks. |

## 1. Custody and execution

I read the [R1 conditions](ASTRA_R1_FRONT86_AUDIT.md), the [R2 decision](ASTRA_R2_FRONT86_AUDIT.md) and [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md). I knew the proposed grades and estimates. This is a retrospective, internal adversarial audit dated 2026-12-25 UTC. I ran release code only on copies under `D:/tmp_astra_front86_r3/`. I made the public archive requests from separate processes. The release starts with frozen aggregates. Its offline results do not depend on the success of those requests.

### 1.1 Preflight

I independently parsed the [root manifest](bundle_p2_v3/SHA256SUMS.txt), checked its external SHA-256, enumerated the directory, and compared the payload hashes before executing either program. The trusted digest was

~~~text
f21338c4530c7c22a4b0e5bcfbdd8bc63e41d1a069d11aa55bc6c3b3fbc92019
~~~

* **27/27 payloads** matched. There were no duplicate paths, case collisions, missing files, extra files or reparse points. Twelve inputs, two programs, five output tables or summaries, four figures and four narratives account for 16,025,384 bytes. The 2,665-byte manifest brings the total to **28 files and 16,028,049 bytes**.
* All four bound files match their adjacent copies byte for byte. I checked the [verdict](bundle_p2_v3/VERDICT.json), [report](bundle_p2_v3/REPORT.md), [red-team audit](bundle_p2_v3/RED_TEAM_AUDIT.md) and [Gate V0](bundle_p2_v3/GATE_V0_REPORT.md). Six JSON documents have unique keys and finite numbers. All 24 text and code files pass the prohibited-dash scan. The 12 CSVs in this actual seal have unique headings and constant row widths.
* [Verifier](bundle_p2_v3/verify_offline.py) SHA-256 `a70028dd7cfe67044b6cd1b965459f49cf5e65beab7134f3bae0840ebaadf084`. [Generator](bundle_p2_v3/reproduce_all.py) SHA-256 `1b40c0ad25b28367e3f0aa0fbb5e8490641fd64ccd3b61e6921f80d25ab86725`. The pinned invocation is now documented in the verifier, the verdict, the report and the red-team audit. Keeping the pin external avoids self-reference.
* The R1 manifest still hashes to `521d17d7c1dd6066636f53394526d0ed7249f00d8e722b61bfd3687a25efef9a` with 17/17 matching payloads. The R2 observation about the pre-existing unlisted 119,607-byte `bundle_p2/__pycache__/reproduce_all.cpython-312.pyc` still applies. R2 retains `ae4a8fcbc51f64144181c56c9840444e6c2de53e595bdff9090c23db0740cac7` with 27/27 and zero extras. All ten non-provenance input files and all four generated CSVs are identical between R2 and R3. I verified the old evidence as found and cannot date or attribute the R1 cache to its creator.

### 1.2 Two sequential cold runs

I started A at 05:09:59 UTC and B at 05:12:12 UTC after A exited. Both had their own fresh bundle, four parent files, temporary directory and empty Matplotlib cache. Windows CPython 3.12.0, NumPy 2.3.5, Matplotlib 3.10.8 and Pillow 12.0.0. I set `OPENBLAS_NUM_THREADS=1`, OMP and MKL threads to one, hash seed zero, disabled user site and bytecode, and kept assertions enabled. I launched this exact command in each copied root.

~~~text
python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 f21338c4530c7c22a4b0e5bcfbdd8bc63e41d1a069d11aa55bc6c3b3fbc92019
~~~

I installed a Python startup audit hook denying every `socket.*` event in each verifier and child, with HTTP, HTTPS and ALL proxies on loopback port 9. **20/20 deliberate socket probes were blocked**, one per process, with no other socket events logged. This covers the Python paths exercised. I made no machine-wide firewall changes.

| Run | Seconds | Exit | Stderr bytes | Empty destination 1 | Empty destination 2 | Reused destination 1 | T1 to T12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 132.298 | 0 | 0 | 9/9 | 9/9 | 9/9 | 12/12 |
| B | 132.198 | 0 | 0 | 9/9 | 9/9 | 9/9 | 12/12 |

An independent exit hook observed starting counts 0, 0, 9 and compared the complete regenerated file sets directly to the sealed bytes before deletion. **54/54 byte comparisons passed**, including the PNGs. Both copies also passed post-run inventory and hash checks. Both stdout streams hash to `cc64bc21ad70c6bf10a4cde4892538a26c00d6f6def2f8979920e15bad765e5d`.

| Permanent tests | Result in each clean run |
|---|---|
| T1 sign flip, T2 shuffle with seed 42, T3 synthetic zero lag, T4 unswap | Each science CLI exited 1, empty stderr, `FAILED_DYNAMIC_ACCEPTANCE_CRITERIA` |
| T5 byte corruption, T6 locally resealed W3 summary forgery | Hash rejection and live recomputation rejection, respectively |
| T7 nonfinite JSON and forbidden dash, T8 nested manifest and duplicate path | All four subcases caught |
| T9 inconsistent 73 across sides, T10 stray bytecode | Both caught |
| T11 W4 headline, T12 leading zero and canonical duplicate | Both child CLIs exited 1 with the expected reasons. The canonical duplicate also failed direct validation. |

### 1.3 Independent negative controls

I changed fresh complete copies, kept both narratives synchronized when testing a verdict change, generated sorted local manifests independently and ran the real verifier without the external pin on local reseals. This separates semantic rejection from the trivial change of manifest hash. With the original external pin, each of the two R2 mutations also failed at the manifest.

| Test | Exit | Observed result |
|---|---:|---|
| R2 W4, remove only the minus sign from `within_object_wise_gaia_dr4.dw4_mag` in both verdicts | 1 | Manifest and narrative sync passed. Received +0.074083, expected -0.074083 mag, tolerance 0.000001. |
| R2 Gaia, give 82 the value `-04284966566` in both CSVs | 1 | Manifest and sync passed. Noncanonical signed decimal rejected. Asteroid 73 retained `-4284966566`. |
| Same collision in canonical notation | 1 | Numeric ID reused across 73 and 82 |
| Leading zero only in comparator, then a different canonical ID only there | 1 each | Bad notation, then cross-table disagreement |
| Change only 73 on side -1 to the ID of 82 | 1 | Inconsistent sides |
| Inject only `data/SHA256SUMS.txt` or only a nested bytecode file | 1 each | Untracked path under original pin |
| Duplicate manifest path, wrong pin, desynchronized parent report, combine `--seal` with pin | 1 each | Four distinct expected rejections |
| Change bulk-swap flag to true, duplicate W4 JSON key | 1 each | Headline mismatch, then duplicate-key error |

The W4 reseal was `21b190fa4d31a64317fdc499de8a5c4a377021afd9b9b63f4bdd4599246b653d`. The ID reseal was `e2cf503771df635dbd0b2082d5d23a3c7d98137f25303c0b4e43aef665a567b8`. The latter preserved 29,893 and 11,620 distinct strings while reducing integer counts to 29,892 and 11,619. Lines 251 to 309 now enforce canonical representation, signed range, unique sides, integer reverse maps and cross-table agreement for the parsed columns.

### 1.4 Two new false acceptances

These were additional tests of the requested ID and verdict guarantees. I made no changes to either program, the sealed expected outputs or the permanent tests. I used the same Python command as in Section 1.2 with the entire pin option omitted. Both altered copies passed their own manifests, parent parity, all three full generations with **27/27** independent file comparisons, the semantic check and **12/12** permanent tests. The last column below records a separate invocation with the original external pin.

| Independent reseal | Unpinned seconds | Exit | Stderr bytes | Original pin exit |
|---|---:|---:|---:|---:|
| Duplicate comparator ID heading, conflicting value for 73 | 136.011 | **0** | 0 | 1 |
| Contradictory numerical solver description in both verdicts | 133.660 | **0** | 0 | 1 |

**A. The same file yields two different Gaia joins.** In `data/gaia_dh_spin_agreement.csv` alone, I appended a second column named `source_id` containing the original IDs. I changed only the first ID of 73 to the valid canonical ID of 82. All 11,620 rows have eight fields. Exactly one row contains conflicting IDs. I left the epoch CSV untouched. The local manifest SHA-256 was `dae2cbb0d863723ac7bbf96eb3ae9b7b875f8a797678cee31a123f5f61c13a75`.

| Reader on the same resealed comparator | ID of 73 | ID of 82 | Distinct numeric IDs |
|---|---:|---:|---:|
| Python `csv.DictReader` | -4284966566 | -4284966476 | 11,620 |
| DuckDB 2.0.1 `read_csv`, header enabled, all columns as text, select `source_id` | -4284966476 | -4284966476 | 11,619 |

The verifier reads dictionaries at lines 270 and 296. Duplicate names have already collapsed to the last column when the otherwise sound integer checks run. DuckDB keeps the first name and renames the last `source_id_1`. I confirmed that both readers recover the same unique IDs on the authentic table. This is a material cross-reader ambiguity for a scientific join. The passing transcript SHA-256 is `220f217edac1d433956699e2f62a964057679a571992e74e2b0ed11c57da8070`.

An earlier variant inserted the second column immediately after the first in both tables and put the leading-zero alias in the first column of 82. That variant passed semantics and replay identity, then exited 1 because T9 could no longer locate its literal three-field prefix at line 794. I count that run as a rejection and distinguish its fixture failure from the complete false acceptance above.

**B. Headline coverage is 131 checks for 132 leaves.** I enumerated 94 floats, 25 integers, one Boolean and 12 strings under `headline_metrics`. I independently perturbed each leaf once, then removed each leaf once, calling the real parity function in a copy. Both sweeps rejected 131/132. The 131 declared paths are unique and include all 119 numeric values, the operational Boolean and 11 strings. Release version and status are also checked. The verifier compares the entire summary to a fresh calculation at line 615 and checks the declared headlines against both summaries. The sole omitted existing leaf in each sweep was `tpm_and_yarkovsky_illustrative_diagnostic_not_e2.solver`.

For the full CLI test I changed the [verdict at line 112](bundle_p2_v3/VERDICT.json#L112) and its parent copy from `exact u=0` to `fixed u=0.02` and from `global residual < 1e-12` to `global residual = 1.6e-7`. I left the two numerical residuals on lines 113 and 114 intact. This recreates the old dark-ring error in a displayed headline while the summary and actual solution correctly say otherwise. Local manifest SHA-256 `468a3cbe911daced51254047f6c3ba55f1e89da544eb47f749d75f5b8d72d477`. Passing transcript SHA-256 `5ca1fce2e376de20a2c17d670abda5f47f3871cd81d672d7d8c71325911be512`.

The fallback at [lines 567 to 573](bundle_p2_v3/verify_offline.py#L567) rejects unspecified numeric or Boolean leaves only. An unlisted string can carry a numerical assertion. This limits the meaning of `131/131`. The physical calculation itself passes Section 4. As a smaller type issue, the parity function accepted JSON integer 0 in place of false through Python equality. It correctly rejected true. This last observation is a function test only.

**Consequence.** The external digest reliably identifies this release. Neither new test defeated the trusted pin or changed the scientific values in the pinned release. The claims about canonical identity and exhaustive local consistency concern what the verifier accepts when a new release is built. A valid local digest cannot resolve conflicting column names or contradictory headline values. The first failure alone blocks an unqualified fail-closed ruling.

## 2. Archive forensics and operational scope

### 2.1 Version, witnesses and priority

[IRSA's V2 definitions](https://irsa.ipac.caltech.edu/data/WISE/NEOWISE_SB/gator_docs/neowisesbprop_colDescriptions.html) connect the date and band counts to the measurements entering a fit. The dated All-Sky association list and MPC astrometry provide external checks on that linkage. Neither identifies the exact exposures selected by the thermal fit.

I repeated the [frozen query](bundle_p2_v3/data/neowise_v2_irsa_query_and_ledger.json) at [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/sync), with CSV output and MAXREC 250000. The first request timed out. The retry returned HTTP 200.

~~~sql
select * from neowisesbpropv2
where mean_jd < 2455415 and n_w3 >= 3 and n_w4 >= 3
  and asteroid_number > 0
~~~

This time **the full response matched the recorded v2 pull**, 11,573,662 bytes and SHA-256 `93944c536e2e31dbfbf67962584df1cc25f0e4b012c4da7d2b552e74611e0fd4`. The ledger distinguishes the R1/R2 stream starting `b8d2c65a`. I cannot assign that difference solely to ordering. I counted **71,138 rows across all types, 68,520 main-belt rows**, then 68,250 eligible rows across 62,837 numbers after requiring B in the fit code, blank notes and no S stack.

* The [PDS registry](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:neowise_diameters_albedos:data:neowise_mainbelt_csv::2.0) independently confirms 178,883 records, 27,020,306 bytes and MD5 `216a0f62e6aafdde1d8114d41a6b2261`. The [provenance manifest](bundle_p2_v3/data/upstream_provenance_manifest.json) records the historical SBN challenge. I made no bypass attempt. The SHA-256 beginning `490b9020` is a deposit lock. **The distribution tested here is IRSA V2.0.** Native SBN bytes, membership and the responsible production step remain unverified.
* The [Väätäinen v3 deposit](https://zenodo.org/records/24495908) returned the expected 337,544-byte ZIP, SHA-256 `8184f106d2095d6fa64a4a8bcccac71bfebb9cdcedbc4ed947a90422639669cf`. The geometry script hash also matches. Conditional on the deposited keys, ranking by descending N3+N4 with earlier JD breaking ties and selecting the next eligible visit more than a day away recovers 14,833 first and 1,495 second visits. Zero band-count mismatches, maximum date difference 0.000005 day. The sign and weight cuts leave 1,486, the phase cuts 1,475 and opposite sides 1,435. All strict keys match.
* Excluding all 14,833 numbers and taking exactly two eligible visits 140 to 210 days apart reproduces the 3,641 holdout keys. Comparing each stored V2 field by object and visit gave zero discrepancies in 31,570 entries for the [strict pairs](bundle_p2_v3/data/neowise_v2_irsa_strict_1435.csv) and 58,256 for the [holdout](bundle_p2_v3/data/neowise_v2_irsa_oos_pairs.csv). These are separate objects sharing the same survey and reduction.

I counted unique uppercase S records from the [MPC observation API](https://data.minorplanetcenter.net/api/get-obs) in 2010 at C51, excluding lowercase spacecraft continuations. A fresh exact-designation query of `allsky_4band_p1ba_mch` within the cryogenic window matched **137/137 quality detections** within eight days of the witness dates by source ID and both magnitudes. My fresh [Masiero et al. Table 1](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/741/68/table1&-out.max=15000&-out.add=recno) slice reproduced all 618 deposited paired count matches and their parameters. Record order alone cannot date an individual fit.

| Number | C51 early/late | IRSA (N3,N4) early/late | All-Sky quality early/late | Two-band error given / reversed, mag |
|---:|---:|---|---:|---:|
| 4599 | 7/22 | (19,20) / (5,5) | 7/21 | 1.695 / 0.229 |
| 4848 | 22/11 | (10,10) / (22,22) | 24/12 | 0.267 / 0.077 |
| 7342 | 14/26 | (25,25) / (14,14) | 14/27 | 0.566 / 0.085 |
| 8016 | 10/20 | (20,19) / (10,9) | 7/25 | 0.541 / 0.177 |

**Gate V0 branch 2 stands.** The [frozen receipts](bundle_p2_v3/data/gate_v0_receipts.json) contain 25 successful HTTP statuses including both SkyDex fields. I did not repeat the entire novelty search. [MacLennan and Emery](https://arxiv.org/abs/1811.02849) previously used WISE data on opposite sides of opposition to study thermophysical properties. Väätäinen has priority for the population eta statistic and the weak paired result. The v3 README reports the manuscript in revision, retaining the statistic with qualified interpretation. The earlier inertia inference was withdrawn. The new contributions under review are the upstream association evidence and a distinct spin-signed photometric measurement.

### 2.2 Four claims that must stay separate

**1. Conditional count discordance.** For 1,350 strict pairs with at least three quality frames per visit I obtain r = +0.143005 between early-minus-late W3 count differences. Requiring both absolute differences to reach four gives **124/330 = 37.58%**, Wilson 95% 32.52% to 42.92%, r = +0.18481. The split is 38/162 prograde and 86/168 retrograde. The four ascending number bins give 1/37, 25/83, 59/140 and 39/70. The third upper bound is 50.42491756%, correctly shown as **50.42%**. Thresholds 2, 3, 5, 6 and 8 give 313/770, 196/504, 91/225, 73/163 and 38/95. None is a catalog-wide swap rate.

**2. Forward assignment and fixed-outcome eta.** I independently integrated projected Planck radiance on the 24 by 48 sunlit mesh, using Bond albedo 0.39 pV, emissivity 0.9 and band corrections at 0.85 Tss. I interpolated the two flux grids before taking magnitude differences. I compared the Euclidean distances of the observed W3 and W4 visit differences to both associations. Spin enters the eta statistic only after assignment. Its estimate is half the prograde minus retrograde difference in group means, with independent object errors within each group.

* Of 580 clean Masiero matches, the observed-residual cut above 0.15 mag gives 287 split 183/97/7. I get r = +0.962863 and -0.963448, slopes +0.88273 and -0.92602. The distinct predicted-separation cut above 0.15 mag gives 447, with 294 retention preferences at z = -6.706 and 153 reversals at +7.210. Substitution of actual V2 matters. Of the 580, 164 include Mas14, and 299/1,160 eta values differ.
* Using actual V2, I recover 980 separated pairs and 391 preferences for reversal. On the 980, eta z changes from -1.523 to -10.190. On all 1,435 the same operation changes -0.0053835 +/- 0.0037588 (z = -1.432) to -0.0302095 +/- 0.0038096 (z = -7.930). Reversing only the 124 count disagreements gives z = -1.976 on all 1,435. The residual side term after 391 reversals is +0.02647 (z = +6.95). Model reuse and photometric selection preclude a causal decomposition of the improvement.
* Among 2,873 quality holdout pairs I obtain 292/652 W3 and 303/660 W4 count disagreements. The comparator in both cases is the quality-frame count. There are 2,831 clean in-range pairs and 486 passing both W3 cuts. The independent classification follows.

| Count signs | Model retains | Model reverses | Mean absolute W3 residual, given to reversed | W4, same order |
|---|---:|---:|---:|---:|
| Agree | 239 | 22 | 0.083 to 0.366 | 0.095 to 0.303 |
| Disagree | 21 | 204 | 0.375 to 0.082 | 0.306 to 0.105 |

**443/486 = 91.15% measures agreement between methods.** Of 261 count-agreement controls, **22 favor reversal photometrically**. For 25580 the error falls from 1.11874 to 0.13699 mag. I found zero instances of the old known-correct label, including space, hyphen or underscore variants, in the 24 text files. The qualification appears in the verdict, report lines 20 and 88, red-team audit, Gate V0 and generated summary. The model stores both control counts. Neither row has fit-member truth labels.

**3. Direct WISE endpoint.** Regressing the clean opposite-side visit differences on D&H spin sign, intercept, log distance ratio and phase difference with HC1 gives these results. Unchanged V2 eta on the same 1,328 gives z = -1.632. The new endpoint changes measurement, eligibility, geometry model and estimator.

| Outcome | Estimate +/- SE | z |
|---|---:|---:|
| W3 mag | -0.119653 +/- 0.004674 | -25.599 |
| W4 mag | -0.091285 +/- 0.004128 | -22.114 |
| 100 dln S | +1.18457 +/- 0.09950 | +11.905 |

**4. Operation. Quarantine ambiguous paired dates or verify individual exposures. Reject bulk swapping.** The [candidate table](bundle_p2_v3/outputs/neowise_v2_candidate_assignments.csv) has all 1,435 keys, 107 rows without model data, 371 insufficient margins and 17 count/model conflicts. I reproduced all available errors and separations within 0.00005 mag. The 391 diagnostic flips include six conflicts. Five separated cases have errors differing by less than 0.01 mag. For 70548 the predicted separation is 0.15086 mag but the two errors are 0.13977 and 0.13945 mag. An operational map would require additional evidence.

## 3. WISE photometry, Gaia spin and provenance

### 3.1 Independent reconstruction

I verified the two local upstream caches referenced by the [manifest](bundle_p2_v3/data/upstream_provenance_manifest.json) before reaggregation.

| Cache under `solar_system_biosignatures_goal/run_01/` | Bytes | SHA-256 |
|---|---:|---|
| `heat/tab.npz` | 316,583,090 | `690bb0d73ea9bac45d78f95466f3d10944ccc93ab79659af82d743210ec95813` |
| `lamp/src.parquet` | 25,532,168 | `7839930ab9cefdd631571d0d2eb26253f06f7cc1bbd330b90ce6a0bf70342048` |

The recorded IRSA fields and 109 two-day slices in MJD [55203,55421) match `heat/get3.py`. All 841,961 cached rows pass the W3 and W4 uncertainty and confusion cuts. Association type A leaves 753,589. Requiring n = 1, W3 > 4 and W4 > 0 leaves 729,554. I decoded the packed numbers, determined the side from projected observer and solar directions and grouped by number and side. W1 and W2 have their own error cuts below 0.20 mag.

* I independently inverted the W3-W4 blackbody color relation on 4,000 logarithmic nodes from 90 to 800 K using the frozen color corrections. The 7,149 calibration frames give median `S = T_col sqrt(r)` of 345.48055 K before the offset. Bisection gives 0.20237638 mag for the imposed 376 K target. All 133 bins keyed by `1000 round(ln(r)/0.03) + round(phase/2)` reproduce to within 0.000000481 K. I formed `E = S/median_bin(S) - 1` per frame.
* All 33,228 frozen epoch keys and counts match. Reconstructed W1 to W4 means, individual available error means, S, E, MJD, distances, phase, H, eccentricity and confusion match to within 0.000000501 in stored units. With 15-day half windows the 1,443 audit rows have 36,250 quality and 34,929 clean frames, strict rows 36,098 and 34,782, holdout rows 71,649 and 69,870. I found no count discrepancies and no added frames at 30 days. This is a cache reaggregation with live witness checks. I did not repeat the full archive download or image calibration.
* The manifest now gives the frame rotation, body-to-observer and body-to-Sun directions, averaging and renormalization. The maximum stored unit-norm error is 7.665e-7. The angle of the normalized mean vectors differs from mean phase by at most 0.053924 degrees for the primary pairs. Thirteen other epochs exceed 0.055 degrees. The worst is (1864,+1), 7.16234 degrees over 100.78 days. The report correctly limits the small bound to the primary sample.
* **Ephemeris precision.** The text still leaves the analytic Earth series unspecified. I used the local `heat/noon.py` solar longitude with Earth radius `1.00014 - 0.01671 cos(g) - 0.00014 cos(2g)` au, g the solar mean anomaly. The largest angular differences from stored epoch directions were 0.000052 degrees for observer and 0.003797 degrees for Sun. W3 changed by 1.2e-8 mag. Substituting ERFA `epv00` daily heliocentric Earth positions interpolated to frame MJD and rotated to the same ecliptic frame changed W3 by -0.00000562 mag, W4 by -0.00000332 mag and 100 dln S by +0.000100 percentage points. Both reconstructions preserve all 1,613 sign checks. This sensitivity check supports the aggregate inference. I could not regenerate identical vector columns from the prose alone.
* The local Gaia cache has 55,510 numbered spins. The documented null taxonomy code -1 occurs on 2,315 epoch rows. I used the verified local cache for the join and did not redownload all ESA partitions. I found zero discrepancies in IDs, signed periods and available primary pole coordinates at frozen precision. The 29,893 epoch numbers and 11,620 comparator numbers share 11,610 numbers. Their union has 29,903 distinct numbers and 29,903 distinct signed IDs. The [Cellino et al. version history](https://arxiv.org/abs/2612.05482v2) dates v1 to December 3 and v2 to December 4, 2026. The [inversion convention](https://arxiv.org/html/2612.05482v2) makes the physical axis `sign(P) p_hat` from the northern pole. A further longitude flip would double-apply the transformation.

### 3.2 Spin comparator

Both [Ďurech and Hanuš files](https://zenodo.org/records/22812438) match their full SHA-256 values. The deposit description says 21,763. I counted **21,758 distinct numbered 27-field primary rows**, 13,583 continuations and 9,436 partial rows. Full solutions take precedence. Requiring every pole at or above +12 degrees or every pole at or below -12 degrees yields 29,856 robust signs. The numerical distinction is now recorded. The [frozen comparator](bundle_p2_v3/data/gaia_dh_spin_agreement.csv) is a selected overlap sample. Shared Gaia photometry limits independence.

I applied the manifest recipe to the fresh Väätäinen v3 geometry and the numbered Gaia cache. First-epoch `agree == 1` and `w >= 0.30` gave 11,980. A frozen clean epoch within 15 days of the first JD gave 11,598. Union with the 1,443 audit members inside the 11,980 added exactly 22. **11,620 keys, zero key differences, zero weight differences, zero D&H sign differences**. Half windows of 5, 8, 10, 20 and 30 days gave the same keys and weights.

The comparison gives 7,925/8,434 agreements under primary-like cuts, 5,484/5,587 with zero flags and 636/719 above 300 h and 30 degrees. The broader direct join gives 22,156 and 1,255/1,430 slow agreements. The [Chawla ZIP](https://zenodo.org/records/25573171) matches 24,134,431 bytes and the recorded SHA-256. I recovered 29,884 matching scores out of 55,488 records with maximum difference below 0.0000005. The score concerns period reliability.

### 3.3 Denominators and estimates

There are 3,335 two-sided objects, 2,445 with at least four clean frames each side and **1,613 numbered asteroids** with pole latitude above 30 degrees and absolute period below 60 h. My independent [JPL numbered-object query](https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=pdes,class,a&sb-kind=a&sb-ns=n&full-prec=true) returned 895,910 objects, SHA-256 `3d7671856457de54b4f3d703a5bb8bf14435777798c863394ecfe3464c4de97a`. This differs from R2 at the stream level, but the selected composition agrees with R2.

* **1,604 belt objects** comprise 1,477 MBA, 120 OMB and 7 IMB. The remaining **nine objects occupy three other [JPL classes](https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html)**. They are Mars crossers 1310, 2204, 6042, 6261, 30856, 41223 and 176871, Apollo 1685 and Amor 1980. The shorthand “9 other orbital classes” refers to nine objects, as the accompanying enumeration makes clear. Both archive samples are entirely in the three belt classes.
* Of 1,613, the overlaps with the 1,328 and 1,443 sets are 796 and 799. Removing the latter leaves **814**. The common four-band subset has **154** before exclusion. The 814 include 61 valid W1, 81 valid W2 and **44 valid in both**. Red-team row R1 now distinguishes all four denominators. R5 contains eight escaped interior pipes and six structural pipes. Each of the eight rows parses into five columns.
* The +1 side precedes the -1 side by 155.978 to 195.149 days, median 170.149. All primary poles have the expected opposite signs against the Sun cross observer vector. Date and side are confounded. The spin reversal across objects supplies identification.

For an independent HC1 fit I subtracted `5 log10(observer distance)` from the magnitudes, formed unsigned + minus - visit differences, and regressed on spin sign, intercept and differences in log heliocentric distance, phase and absolute pole projections onto the observer and Sun. I used a pseudoinverse and the object influence covariance with factor n/(n-k). The coefficient of spin is afternoon minus morning. Negative magnitude means brighter afternoon.

| Outcome | N | Estimate +/- HC1 SE | z | Same four bands, N = 154, estimate (z) |
|---|---:|---:|---:|---:|
| W1 mag | 224 | +0.001792 +/- 0.024764 | +0.072 | -0.009523 (-0.359) |
| W2 mag | 249 | -0.082348 +/- 0.021054 | -3.911 | -0.076728 (-3.540) |
| W3 mag | 1,613 | -0.097192 +/- 0.003584 | -27.117 | -0.117657 (-12.078) |
| W4 mag | 1,613 | -0.074083 +/- 0.003180 | -23.298 | -0.094479 (-11.625) |
| W3-W4 mag | 1,613 | -0.023109 +/- 0.002165 | -10.675 | -0.023178 (-7.081) |
| 100 dln S | 1,613 | +0.950135 +/- 0.094202 | +10.086 | +1.016171 (+7.178) |
| 100 dE | 1,613 | +0.916143 +/- 0.090278 | +10.148 | +0.984279 (+6.570) |

**Additional matched test.** I differenced bands before fitting so their covariance enters directly. For the 154 objects, W3 minus W1 gives -0.108134 +/- 0.029598 mag (z = -3.65) and W4 minus W1 gives -0.084956 +/- 0.028715 (z = -2.96). Even on the 44-object intersection I obtain z = -2.51 and -2.29 respectively. This weakens a common achromatic cross-section explanation. It cannot certify thermal purity. W3, W4 and their color proxy are correlated.

### 3.4 Controls, nulls and trend

I recovered all 25 rows in the [paired sensitivity table](bundle_p2_v3/outputs/confounder_battery_paired.csv) including N, three coefficients, their errors and z at printed precision.

| Selection | N | W3 mag (z) | W4 mag (z) | 100 dln S (z) |
|---|---:|---:|---:|---:|
| Prograde | 819 | -0.062577 (-5.91) | -0.051189 (-5.39) | +0.796 (+2.62) |
| Retrograde, oriented | 794 | -0.115176 (-12.32) | -0.073456 (-7.45) | +1.321 (+4.62) |
| Belt only | 1,604 | -0.096868 (-26.98) | -0.073722 (-23.18) | +0.954 (+10.08) |
| Chawla score at least 0.8 | 933 | -0.129408 (-35.28) | -0.096395 (-26.60) | +1.361 (+12.43) |
| Exclude swap audit | 814 | -0.074674 (-13.60) | -0.057933 (-11.96) | +0.675 (+4.51) |
| Exclude all three archive tables | 220 | -0.090081 (-8.71) | -0.076412 (-7.90) | +0.505 (+1.77) |

Of the 814, 594 occur in the newer holdout. The stronger exclusion preserves the two flux signals but leaves the color proxy individually inconclusive. The primary side coefficient is +0.025465 +/- 0.007002 mag (z = +3.64). Allowing all four nuisance slopes to interact with spin leaves W3 -0.088877 +/- 0.007063 (z = -12.58). Replacing 672 poles gives -0.097484 (z = -27.20). Removing the color offset gives +0.91759% from frames and +0.95760% from epoch means. Calibrated epoch means give +0.98912%.

* **Randomization.** I repeated 10,000 global shuffles per observable, seeds 20261225 to 20261228. The W3 projection gives -0.096814 mag, SD 0.004344, ratio -22.288. Refitting the partial coefficient gives -0.097192, SD 0.004354, ratio -22.321. Full ratios for W4, S and W1 are -20.334, +9.757 and +0.073. Absolute exceedances were 0, 0, 0 and 9,430 for W3, W4, S and W1. Restricting permutations to joint visit weeks from MJD 55203, 15-degree latitude bins and flag status gives 192 strata with 1,507 objects in mixed-sign groups. Seed 8617 yields means **-0.01645828 mag, -0.01172822 mag, +0.18289088%**, matching **-0.01646, -0.01173, +0.1829%**. All three give 0/10,000. The plus-one simulation floor is 1/10,001. These draws neither resolve extreme Gaussian tails nor prove exchangeability.
* **Latitude and period.** The five latitude bins total 1,839. W4 softens from -0.093193 to -0.086931 mag in the last step. From 4 to 6 h into the fastest bin W3 moves from -0.122487 to -0.118301 and W4 from -0.088622 to -0.074458. “Generally strengthens” fits the evidence. The reported one-amplitude sine reference on the rounded bin summaries gives chi-square 21.15 and 19.31 on four degrees of freedom, p = 0.000296 and 0.000684. My full-precision values are 21.152 and 19.311. This rejects the specified magnitude scaling. The low-projection W3 control gives z = -0.029 for 123 and +0.031 for the 95 geometry-consistent cases.
* **Slow endpoint.** Only 76 of the 181 slow WISE pairs belong to the 719 comparison objects. The direct optical join lists 84, with 75 sign agreements and 67 periods agreeing within 1%. Those 67 yield W3 -0.002942 +/- 0.042971 mag. The 181 have median score 0.073364, none at 0.8 or higher and only 14 with zero flags. W3 -0.030647 +/- 0.022803 and 100 dln S +0.1687 +/- 0.3067 leave room for appreciable lag.
* **Single-side test.** Of 21,595 eligible single-side objects, 14,448 pass the primary cuts. The four spin/side cells contain 3,496, 3,687, 3,379 and 3,886. I obtain 100 dE +0.743517 +/- 0.092704 (z = +8.020), permutation SD 0.093329 and 0/10,000 exceedances. Adding covariates gives +0.873887 (z = +10.183). Longitude harmonics and their spin interactions leave +0.891975 +/- 0.237593 (z = +3.754). The loss of precision cautions against ignoring the scan pattern.

## 4. Thermal solver and the limit of the physical interpretation

### 4.1 Residual over every ring

I inspected the actual iterates in a scratch copy. [Generator lines 544 to 562](bundle_p2_v3/reproduce_all.py#L544) initialize the entire permanently dark ring to zero and evaluate the residual after both branches. I traced the residual line and independently evaluated the complete temperature array at every thermal-parameter node with a complex Fourier transform. I also solved the problem separately using a circulant conduction matrix, a mean-power initial temperature and positivity-damped Newton steps.

~~~text
u^4 + Theta_ss F^-1[sqrt(i k) F(u)] = max(0, n dot s)
~~~

The Nyquist contribution is real. Both latitudes are 15 degrees. Exact phase 20 degrees requires a longitude difference of 20.71317173 degrees. The 20-degree longitude benchmark instead has phase 19.312 degrees.

| Diagnostic across ten nodes | 120 x 24 | 240 x 48 |
|---|---:|---:|
| Ring residual evaluations observed | 240 | 480 |
| Permanently dark rings per node | 2 | 4 |
| Maximum dark u and dark residual | 0 and 0 | 0 and 0 |
| Release global maximum | 8.832e-13 | 9.798e-13 |
| Independent Fourier evaluation on release surfaces | 8.865e-13 | 9.810e-13 |
| Separate solution, global maximum | 1.739e-13 | 1.975e-13 |
| Covariance fit Gamma, chi-square on 13 degrees of freedom | 36.18, 43.39 | 36.18, 43.43 |
| Diagonal reference Gamma, chi-square | 30.89, 14.29 | 30.89, 14.30 |
| Color Gamma, chi-square on 6 degrees of freedom | 56.37, 1.83 | 56.37, 1.83 |

The global residual is **below 1e-12 on both sampled grids**, including all 60 dark evaluations. The R2 defect of assigning 0.02 and skipping the dark residual is gone. The independent solution agrees with the release's disk contrasts at each resolution to better than 1.3e-13 mag and 1.5e-14 in dln T.

My maximum absolute changes on refinement are **2.91040224e-5 mag W3, 2.66896366e-5 mag W4 and 7.32930285e-6 in dln T**. The report and structured outputs give these to appropriate precision. The generator now enforces the 1e-12 residual threshold, observable differences below 1e-4 and stability of the covariance and color fits. On the 240-point Gamma grid from 5 to 220 SI I also recovered unchanged zero-based indices 125, 115 and 153 for covariance, diagonal and color. This establishes stability at the displayed sampling. The grid error is finite.

### 4.2 Physical limits

The [seven period bins](bundle_p2_v3/outputs/period_scaling_7bins.csv) contain 162, 319, 430, 382, 320, 389 and 181 pairs. Their W3/W4 HC1 correlations are 0.8359, 0.8196, 0.8009, 0.7956, 0.7690, 0.9451 and 0.9501. I whitened the two residuals per bin with the Cholesky factor of the influence covariance and recovered the table at attenuation 0.7741. A covariance chi-square of 43.43/13 is poor. At attenuation one the flux and color scales move to 22.50 and 45.88. Color reuses the same photons. Geometry, attenuation, period errors and surface properties remain entangled.

I independently recalculated the [direct subsolar convention](https://doi.org/10.3847/PSJ/ad0226), `Theta_ss = Gamma sqrt(2 pi/P)/(epsilon sigma Tss^3)` and `f = Theta_ss/(2 + 2 Theta_ss + Theta_ss^2)`. For 10 km, 2.7 au, Bond albedo 0.05, 8 h and density 2,000 kg/m³, the two scales give 3.39216e-5 and 3.78784e-5 au/Myr. For 3 and 1 km at 2.5 au, 0.06 and 6 h the mean Gamma yields 1.26298e-4 and 3.78894e-4 au/Myr. These are **maximum absolute diurnal projections** for unit absolute obliquity cosine. Zero and 180 degrees have opposite signs.

**The withdrawals hold.** The verdict, report, red-team audit and [generated summary](bundle_p2_v3/outputs/results_summary.json) keep quantitative inertia, roughness attribution and typical or measured orbital drift outside E2. The numerical acceptance gate tests solver stability. It does not validate the surface model.

## 5. Native PNG audit

I inspected all four sealed PNGs at 1:1 across 24 overlapping lossless viewports, covering every pixel of all eight panels. I instrumented a separate 300 dpi Matplotlib render and verified byte identity for all four. I captured the text objects actually drawn, tested their bounding boxes against each other and the canvas, and checked measured interval endpoints against their axes. Coordinates below are pixels from the top left.

| Figure | Native pixels | Drawn text boxes | Measured intervals | Text collisions | Clipped labels or intervals |
|---|---:|---:|---:|---:|---:|
| [1. Multiband and shuffles](bundle_p2_v3/figures/fig1_within_object_multiband_and_nulls.png) | 3720 x 1500 | 39 | 8 | 0 | 0 |
| [2. Period and latitude](bundle_p2_v3/figures/fig2_period_obliquity_tpm_scaling.png) | 3720 x 1500 | 42 | 24 | 0 | 0 |
| [3. Archive](bundle_p2_v3/figures/fig3_neowise_v2_epoch_swap_bug.png) | 3720 x 1530 | 44 | 4 | 0 | 0 |
| [4. Subgroups](bundle_p2_v3/figures/fig4_population_cross_section_and_confounders.png) | 4380 x 2040 | 79 | 31 | 0 | 0 |
| **Total** | | **204** | **67** | **0** | **0** |

* **Figure 1 passes.** The blue series has isolated points and intervals. The orange dashed line joins the common sample only. The old W1/W2 crossings by the blue connector are gone. Panel a reads “Thermal-dominated bands”. All four leaders stay off the horizontal zero guide. The legend distinguishes 224, 249, 1,613 and 154 with the offsets. Panel b distinguishes the -0.0968 projection from the -0.0972 partial fit and shows the restricted mean -0.0165.
* **Figure 2 passes.** The zero line is at y = 468.8. The slow box spans y = 852.9 to 960.6 and its arrow y = 750.4 to 848.7. Both clear the line. The low-projection box and arrow end by y = 408.4 above zero. The period offsets are now +/-6%, separating the close pair near 138 h. Panel b describes strengthening with absolute beta and rejection of the exact sine reference. The monotonic qualifier is gone. The slow annotation reads `100 dln S` and separates 636/719 from 76/181.
* **Figure 3 passes.** The upper-left legend spans x = 310.9 to 872.4 and y = 227.5 to 414.5. The x = 0 guide is at pixel 1031.8. Neither diagonal enters the legend, with the highest drawn endpoint at y = 498.5. The inset now lists four items covering count discordance, actual V2 eta with the 447-object comparison, the new 1,328-object `100 dln S` endpoint and quarantine with rejection of bulk swaps. The 183/97/7 scatter split, 330 count denominator and four Wilson intervals agree. Natural scatter overplotting is expressly acknowledged in the report and red-team audit. I still count 265 blue center pairs closer than one 13.18-pixel marker diameter, with the nearest only 0.66 pixel apart. The narrower graphical claim is appropriate.
* **Figure 4 passes.** The labels are `Mean r < 2.65 AU` and `Mean r >= 3.05 AU`. They select 418 and 661 pairs, respectively. Their W3 z values round to -11.0 and -19.6. I matched all 19 paired and 12 single-side N and z annotations to the independent calculations at display precision. The 5,484/5,587 agreement fraction belongs to the comparison sample. The plotted zero-flag subgroup has 1,075 pairs.

I found no remaining annotation-leader or legend crossings of the specified zero and diagonal guides. Measured intervals, symbols and curves can naturally meet. This judgment concerns scientific legibility and the stated edits.

## 6. Scale v1.0 ruling and disposition

**Primary S · E2 · [INFRA].** A substantial selected subset of cryogenic paired IRSA V2.0 fits has date associations in tension with dated exposure evidence, and plausible reassociation materially changes a published-data inference. As with [Stripe 82, anchor #1450](https://github.com/macrogrants/skydex/pull/1450), users should change a shared archival practice. The action justified here is per-fit verification or quarantine. If the true fit-member lists validated the dates and the original selection filters reproduced the apparent reversals, the misassociation interpretation would fail. Individual assignments, production cause and causal share of the weak paired result remain at most E1. Infrastructure has an S · E3 ceiling.

**Secondary A · E2 · [PHYS].** The specified opposite-side WISE photometry signed by Gaia DR4 shows a brighter, bluer afternoon. The matched wavelength contrast, alternate poles, scan controls and restricted nulls support a measured physical variation. Thermal storage is plausible. As for [anchor #1472](https://github.com/macrogrants/skydex/pull/1472), identifying a variation and uniquely identifying its cause require different evidence. A calibrated matched analysis removing the spin interaction or finding an equally large reflected-light effect would challenge the lag interpretation. The result merits a standalone measurement. Its present calibration does not establish a transferable material parameter.

The archive finding takes portfolio precedence. The grades do not add. **Box 16 remains external pending.** External recovery of the archive defect or a validated correction, and independent recovery of the photometric contrast and controls, are the respective routes toward E3. These internal calculations reuse the underlying survey. I did not publish the work, submit it or contact other people.

### Required before certification of a successor

1. **Reject ambiguous CSV columns before dictionary parsing.** Check unique required headings and row width for both Gaia-bearing inputs in the verifier and generator. Add the comparator-only contradictory join in Section 1.4 as a real unpinned CLI regression. Require a specific schema rejection before any science replay. Preserve the existing canonical integer and cross-table checks.
2. **Close the headline schema.** Derive the numerical solver statement from the live structured dark-ring and residual fields, or move descriptive prose outside the metric block and constrain the remaining path set and types exactly. Test the contradictory solver string and reject a numeric replacement for an operational Boolean. Preserve all 131 current comparisons.
3. **Keep the present evidence intact.** A successor needs its own external digest, inventory check, synchronized narratives, two cold invocations and independent repeats of both old and new mutations. For upstream precision I also recommend naming the exact Earth series and time convention. The observed ephemeris sensitivity does not change either grade.

I checked the preserved bundles, four adjacent narratives and both earlier audit reports against my preflight snapshot. The 81 file hashes and modification times were unchanged. The only requested addition in the evidence directory is this report.

The two original R2 escapes are closed and the scientific and graphical corrections stand. The new false acceptances prevent an unconditional fail-closed certification of this release. Neither finding is killed.

VERDICT: ASTRA_NEEDS_FIX
