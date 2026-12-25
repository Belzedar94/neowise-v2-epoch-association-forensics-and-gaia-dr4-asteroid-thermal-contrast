S · E2 · [INFRA] + A · E2 · [PHYS]

# ASTRA_R1 independent referee report for Front 86

**The submitted P2 release requires major corrections.** The grades on line 1 apply to the two findings that survive the audit, in portfolio order. I withhold certification of both exact claims in `VERDICT.json`. The archive finding changes which observations a user can safely time-tag. The physical finding is a strong, independently recalculated, spin-dependent afternoon excess.

| Finding retained at E2 | Limit on the inference |
|---|---|
| A substantial subset of paired cryogenic main-belt fits distributed in NEOWISE V2.0 has an epoch association inconsistent with the dated WISE data. Reversing the association predicts the measurements much better for many objects. The inconsistency is upstream of the Väätäinen extraction. | 124/330 counts discordant signs in a selected sample. Individual fit membership, the production step responsible and the claim that swaps explain the entire paired null remain unresolved. |
| Opposite-side WISE photometry signed by Gaia DR4 spin gives a brighter and bluer afternoon in both spin groups, as predicted for diurnal heat storage. The effect survives substantial changes of sample, geometry, controls and estimator. | The data do not establish purity, exact sine scaling, a unique thermal inertia, an amount of roughness or measured orbital drift. |

The decisive check keeps the original outcome fixed. I recovered **z = -1.432** for the original 1,435-object beaming-parameter test directly from the live V2.0 distribution. Reversing 391 photometrically preferred associations while keeping the same objects and estimator gives **-7.930** as a diagnostic. The independently recovered **-25.599** measures W3 magnitude on 1,328 objects with a different estimator. The first comparison implicates the archive. The second demonstrates a useful way to measure the asymmetry. Equating them would misstate both results.

## 1. Scope, evidence and custody

Audit date 2026-12-25 UTC. The release under test is `86_wise_gaia_dr4_asteroid_thermal_lag/bundle_p2/`. I read `VERDICT.json`, `REPORT.md`, `RED_TEAM_AUDIT.md`, `GATE_V0_REPORT.md`, `verify_offline.py`, `reproduce_all.py`, `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0 and `PLAYBOOK_PRE_RELEASE_FORENSICS.md`. I used the claims and cuts as supplied. I had seen the proposed grades and results. The following extensions are retrospective stress tests, with no claim of prospective blinding. I separated execution of the supplied code, independent numerical implementations, reads of the local prefiltered exposure cache and fresh archive requests.

All experiments used disposable files under `D:/tmp_astra_front86_r1/`. I kept the original bundle read-only. The only intended release-tree addition is this referee report. The external pin authenticates the manifest and its payloads. The four narrative and verdict files above sit outside that chain. The receipt in `data/upstream_provenance_manifest.json` says the epoch aggregates are computed by `reproduce_all.py`. That script actually reads them from CSV.

### 1.1 Independent inventory and two sequential offline runs

* The exact SHA-256 of `SHA256SUMS.txt` is `521d17d7c1dd6066636f53394526d0ed7249f00d8e722b61bfd3687a25efef9a`. I compared the pin before trusting the list, required distinct relative paths, enumerated files independently and recomputed every payload hash. **17/17 matched, 0 missing, 0 extra** after excluding only the manifest at the root. Seven data files, two programs, four output files and four PNGs.
* The payloads total 13,799,833 bytes. Including the 1,714-byte manifest gives 13,801,547 bytes, about 13.80 MB or 13.16 MiB. The supplied 13.21 MB size does not match that inventory. The digest resolves the identity.
* Each fresh copy had its own temporary directory and copies of the four adjacent documents. In Windows CPython 3.12.0 with NumPy 2.3.5 and Matplotlib 3.10.8 I set `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` and ran `python -B -W error::RuntimeWarning verify_offline.py`. User site packages were disabled. A Python audit hook blocked every `socket.*` event in the verifier and each of its three fresh Python children. Both preliminary socket creation probes were denied. No further socket attempts were logged. Proxies pointed to loopback port 9. This was process-level isolation for the tested Python paths. I make no machine-wide firewall or air-gap claim.

| Copy in execution order | Elapsed s | Exit | Stderr bytes | Two empty destinations and one populated destination |
|---|---:|---:|---:|---|
| A | 166.33 | 0 | 0 | 8/8 identical to sealed in each run |
| B | 176.09 | 0 | 0 | 8/8 identical to sealed in each run |

The copies retained their exact payload hashes. All 48 regenerated file comparisons passed. Both verifier transcripts also had SHA-256 `bdba0c8ac4684d504f3de1813c9dfaeefb1a35bbcf0b36d7bb96d2a64a1ab42e`. Strict JSON, dash checks and the seven built-in probes passed in both. The verifier regenerates derived data using the same implementation. Byte identity alone cannot validate a join, calibrate a null or check a differential equation.

### 1.2 Independent corruption tests

Each mutation started from a clean disposable copy. The external pin plus strict file inventory rejected **every** altered tree. The following results refer to the bundled verifier alone.

| Mutation | Observed exit | Interpretation |
|---|---:|---|
| Flip one byte in a PNG, leave manifest unchanged | 1 | Correct digest rejection |
| Change a digest in the manifest | 1 | Correct file mismatch rejection |
| Remove `data/wise_allsky_s_medians.csv` | 1 | Missing input rejected |
| Add ordinary unlisted file | 1 | Extra file rejected |
| Insert nonfinite JSON and reseal locally | 1 | Strict parser rejected it |
| Change primary W3 to -0.333 in the summary and reseal locally | 1 | Recalculation rejected it |
| Add only `data/SHA256SUMS.txt`, leave the original root pin intact | **0** | False pass with an untracked file |
| Change only the first ID of asteroid 73 on side -1 from `-4284966566` to asteroid 82's `-4284966476` and regenerate the local manifest | **0** | False pass despite a broken two-side identity and reused ID |

The last two successful runs had empty stderr. The second changes the root digest and fails external pinning. The first survives the pin unless the complete inventory is checked. Neither defect was present in the original data. In `verify_offline.py` lines 80-112 a dictionary can overwrite duplicate paths, the walk exempts any file named `SHA256SUMS.txt` and skips cache directories. Lines 194 onward test the spelling of an ID without enforcing the object-to-source bijection. An ID can pass the numeric format check while pointing to another object.

The built-in tests cover sign reversal, shuffle, imposed null, synthetic count repair, a corrupt byte, a resealed output and invalid text. A separate direct run with `--skip-figures --tamper-flip-spins` printed `FAILED_DYNAMIC_ACCEPTANCE_CRITERIA` and W3 z = +27.1 yet returned 0. The wrapper checks the status for that built-in probe. An automated caller of the science CLI could miss a failure. The dynamic gates around `reproduce_all.py` lines 1340 onward do not test physical normalization, covariance, exact scaling, priority or the original eta recovery. **Strict fail-closed behavior is disproved.**

## 2. Live archive chain and Gate V0

### 2.1 Whose assignment is this?

The [concept DOI](https://doi.org/10.5281/zenodo.23656991) and Zenodo record API led to [Ilpo Väätäinen v3](https://zenodo.org/records/24495908), dated 2026-11-24. I obtained the [README](https://zenodo.org/records/24495908/files/README.md?download=1) and [code-and-results.zip](https://zenodo.org/records/24495908/files/code-and-results.zip?download=1). The ZIP was 337,544 bytes, MD5 `8ea10f7b6f271b2014cf1cc25aa5651e` matching the record, SHA-256 `8184f106d2095d6fa64a4a8bcccac71bfebb9cdcedbc4ed947a90422639669cf`. The public record describes ICARUS-D-26-00687 as in revision. The author retained the preregistered statistic, qualified its interpretation after systematics checks and withdrew the earlier inertia inference. Calling the manuscript or the exploratory paired test itself withdrawn is misleading.

I inspected the actual `geometry_b1.py`, SHA-256 `78433cf6a73afa3c8b68ec8dcc10ca9a5287f8efd3af2a6476b0cbdb4aa74395`. At line 38 the literal expressions `jd = float(r[5])` and `nw3, nw4 = int(r[8]), int(r[9])` use the same CSV record. Lines 39-45 apply the filters, sort by largest N3+N4 with earlier JD breaking ties, and carry the tuple together. The writer near line 96 preserves it. `explore_pairs.py` lines 41-46 select the other row more than one day away by the same rule, and lines 88-103 apply the pair cuts. `analysis.py` lines 20-35 associate eta by number and JD within 0.0001 day. A per-number geometry cache could in principle stale a vector, but it cannot transplant the recorded counts. The deposit contains rounded geometry tables. It omits the native PDS CSV with the fits. Its lock cites SHA-256 `490b90209589212bc285e4dbd49354b77e9b59419c1f3c6224d93c797c9d0214` for that CSV.

I checked the following routes independently.

1. The [SBN resource](https://sbn.psi.edu/pds/resource/neowisediam.html) was live. Direct CSV and XML retrieval from the linked SBN archive returned HTTP 403 challenge responses. I did not bypass them. The [PDS registry product](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:neowise_diameters_albedos:data:neowise_mainbelt_csv::2.0) in the [2.0 collection](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:neowise_diameters_albedos:data::2.0/members) describes 178,883 records, 27,020,306 bytes, MD5 `216a0f62e6aafdde1d8114d41a6b2261`. Its 22-field schema places mean JD, N3, N4 and beaming parameter at zero-based indices 5, 8, 9 and 17. Mean JD pertains to the measurements of the fit. I could not personally hash the original SBN bytes.
2. [NASA/IPAC IRSA TAP](https://irsa.ipac.caltech.edu/TAP/sync) provides the [V2 catalog](https://irsa.ipac.caltech.edu/data/WISE/NEOWISE_SB/gator_docs/neowisesbprop_colDescriptions.html). With CSV format and MAXREC = 250000 the following query returned HTTP 200, 11,573,662 bytes of CSV including 68,520 main-belt rows. The response SHA-256 was `b8d2c65af6699883149dcbc37a18afdb6dc93d8e713cf999f9279b873b45b38a`. Database order is immaterial. Selection used `type='mainbelt'`, a fit code containing B, blank notes and exclusion of stacks flagged S. I repeated selection and matching conditional on the deposited object numbers. I did not reconstruct the full original orbital candidate list.

~~~sql
select * from neowisesbpropv2
where mean_jd < 2455415 and n_w3 >= 3 and n_w4 >= 3
  and asteroid_number > 0
~~~

3. An earlier [independent Parquet conversion](https://huggingface.co/datasets/juliensimon/neowise-asteroid-properties/tree/f16c06e486c4542e8e68e01f06df5c0811920e1f) and [Julien Simon's import code](https://github.com/juliensimon/space-datasets/blob/8178872a495c3bcad735d9c4ce0fd8884f40f646/scripts/update-neowise.py#L196-L220) provide a second extraction path predating the November deposit. The file SHA-256 was `584562885495d7c33c2e95d4ae31713ad1a2981eaf04e07981cad043ad2f1e75`. All 178,883 main-belt records were present before requiring numbers. This is shared source material, so it tests transcription and provenance.

**Result.** Each distribution independently recovered all 14,833 first and 1,495 second rows, with exactly one time match per deposited number and epoch, maximum JD difference 0.000005 day and zero W3/W4 count differences. Across all 1,435 eligible pairs the two distributions agree on date, four counts, diameter, visible albedo, eta and reference for both epochs. This rules out a Väätäinen-only JD/count swap or ambiguous eta lookup for this sample. It cannot say which code originally associated the dates with the fits, or whether the date field or the fit block moved. A native byte receipt and the input detection lists for each fit would settle different questions.

### 2.2 Four dated witnesses

I queried the [MPC observation service](https://data.minorplanetcenter.net/api/get-obs) by GET with JSON such as `{"desigs":["4599"],"output_format":["OBS80"]}`. I retained station C51 in 2010 and counted unique upper-case S observation records. The matching lower-case s spacecraft position records are continuations. All dates in the first table are UTC in 2010. The number in parentheses is the count that day. E and L always mean the early and late visits.

| Object | C51 early | C51 late | Totals E/L | IRSA V2 mean JD E / L |
|---|---|---|---:|---|
| 4599 | Jan 08 (7) | Jun 17 (12), 18 (2), 20 (8) | 7/22 | 2455204.7784380 / 2455366.4728905 |
| 4848 | Feb 03 (1), 04 (9), 06 (4), 07 (8) | Jul 26 (8), 27 (3) | 22/11 | 2455233.3296415 / 2455404.3097875 |
| 7342 | Jan 25 (9), 26 (5) | Jul 17 (2), 18 (9), 20 (3), 21 (10), 22 (2) | 14/26 | 2455222.3455250 / 2455397.4320270 |
| 8016 | Jan 19 (3), 20 (7) | Jul 16 (2), 17 (4), 20 (7), 21 (7) | 10/20 | 2455216.7888160 / 2455396.7006630 |

The [full Masiero et al. 2011 Table 1 at VizieR](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/741/68/table1&-out.max=unlimited&-out.add=recno) yielded 139,480 rows, SHA-256 `3728c6cfd04ca37e64d0d4a245b49e506b0f1f30f6101637537c3bf4d4f11ba1`. I matched the numbered object and the unique ordered pair (N3,N4) to each fit. VizieR supplies record numbers and fits but no epoch column here. Its record order cannot independently date a fit. All four witnesses are Mas11.

| Object | V2 (N3,N4) E / L | V2 eta E / L | VizieR record numbers and (N3,N4) in file order | All-Sky available W3 E/L | Quality E/L | Clean E/L |
|---|---|---|---|---:|---:|---:|
| 4599 | (19,20) / (5,5) | 0.811 / 0.995 | 3684 (5,5), 3685 (19,20) | 7/21 | 7/21 | 7/21 |
| 4848 | (10,10) / (22,22) | 0.884 / 0.846 | 3884 (22,22), 3885 (10,10) | 25/12 | 24/12 | 24/12 |
| 7342 | (25,25) / (14,14) | 0.963 / 1.008 | 5773 (14,14), 5774 (25,25) | 14/27 | 14/27 | 14/25 |
| 8016 | (20,19) / (10,9) | 1.366 / 0.859 | 6293 (10,9), 6294 (20,19) | 11/26 | 7/25 | 7/25 |

I also obtained eight HTTP 200 [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/sync) cones in `allsky_4band_p1ba_mch` centered on the cache positions, radius equal to the maximum projected offset plus 0.25 degree, within 8 days of the respective JD. I reselected the exact numbered designation. Available W3 counts use non-null photometry. Quality requires 0 < e3 < 0.15, 0 < e4 < 0.20 and 0 <= mconf < 5. Clean additionally requires n = 1, W3 > 4 and W4 > 0. All **137** quality source IDs matched the cache as sets per visit and the largest W3 or W4 magnitude discrepancy was zero. Counts labeled `nraw` in P2 already include the quality cut.

For every witness the large-count visit in both C51 and All-Sky contradicts the V2 ordering. The two-band forward comparison favors reversal for all four. An average date can fall in a gap between exposures. The conflict is the **association** of two valid visit dates with the fitted rows. Astrometric submissions, association-list entries and detections retained in a thermal fit need not have identical counts. The four named examples were selected as witnesses and cannot estimate prevalence.

### 2.3 Priority search

I repeated live requests starting at 02:31 UTC on 2026-12-25. I treated throttling as missing evidence until the two affected arXiv queries returned HTTP 200 on retry. I found **no earlier report of this specific V2 date/fit reversal or this exact DR4 spin by All-Sky paired experiment** within this search. Priority is bounded by the snapshot, search language, indexing and accessible files.

* The [arXiv API](https://export.arxiv.org/api/query) searches combined Gaia DR4 with asteroid, Solar System or SSO (17 results), WISE with asteroid and morning, afternoon, thermal lag or pre-opposition (0), NEOWISE with Mean_JD, epoch swap, epoch assignment or beaming parameter (8), NEOWISE with asteroid, thermal inertia and spin (1), and Gaia DR4 with WISE or NEOWISE plus spin or asteroid (1). I inspected the [Cellino et al. v2 paper](https://arxiv.org/abs/2612.05482v2), its 18-page PDF and source. It supplies spin solutions and conventions. It does not report this infrared pairing or archive anomaly. [MacLennan and Emery](https://arxiv.org/abs/1811.02849) already discuss the use of pre/post-opposition thermal asymmetry. The physical principle and the use of WISE to probe it have prior art.
* I checked the [SkyDex tree](https://github.com/macrogrants/skydex/tree/916ff705d61f650bacf3999bcb30db4543127d52) at `916ff705d61f650bacf3999bcb30db4543127d52`, 38,400 entries without truncation. All 32,213 downloaded file blobs matched the tree. The text sweep included 7,745 CSVs, 6,178 under `findings/code`, plus findings, source, metadata and the two open PRs [3474](https://github.com/macrogrants/skydex/pull/3474) and [2176](https://github.com/macrogrants/skydex/pull/2176). I used filename, DOI, author, reversal, lag and joint WISE/spin terms. The [Kirkwood spin study](https://github.com/macrogrants/skydex/blob/916ff705d61f650bacf3999bcb30db4543127d52/findings/gaia-dr4-kirkwood-yarkovsky-spin-shadows.md) and object-specific work ask different questions. Binary attachments did not receive an exhaustive full-text search.
* [Zenodo](https://zenodo.org/search?q=neowise_mainbelt) searches included the literal table name and NEOWISE with Mean_JD (zero each), lag, beaming, spin sense, DR4 rotation and author combinations. I inspected the relevant deposits and supplementary material including [Väätäinen v3](https://zenodo.org/records/24495908), the [astrometric Yarkovsky work](https://zenodo.org/records/25572599), [period reliability](https://zenodo.org/records/25573171) and [NASA checks](https://zenodo.org/records/25095930). Väätäinen has clear priority for the population test and the anomalously weak two-epoch result. Retain Gate V0 branch 2 with explicit credit. There is no basis here for claiming the first detection of asteroid thermal lag in general.

## 3. Archive statistics and causal test

### 3.1 Denominators and count disagreement

I rebuilt the geometry joins by number, date, epoch sign and count pair. Of 1,495 deposited second epochs, eight fail the weight threshold and one fails sign agreement, leaving 1,486. The two phase cuts [10,40) degrees leave 1,475 and rejection of 40 same-side pairs leaves 1,435. Requiring opposite signs before the phase cuts instead gives 1,445. The frozen audit CSV has 1,443 of those. Numbers 283886 and 299252 are absent from the A-type cache. Its ten extra objects relative to the phase-cut sample are 988, 1768, 4049, 5060, 6064, 7771, 25969, 26507, 52544 and 240151. All 1,350 count-test and 1,328 clean recovery objects are inside the strict 1,435. I found zero discrepancies in the frozen JD, N3, N4, S or spin-sense columns.

For each pair let x be V2 N3(E) minus N3(L) and y be the quality All-Sky count difference. Requiring three or more quality frames per visit gives 1,350 pairs with r = +0.143005. Requiring both absolute differences at least four gives **124/330 = 37.5758%** with xy < 0. Wilson 95% interval 32.52% to 42.92%, conditional on this selection. The correlation within those 330 is +0.18481. The last column below is the correlation within each selected bin.

| Number range | Disagreements / N | Percent | Wilson 95% in percent | r |
|---|---:|---:|---:|---:|
| Below 2,000 | 1/37 | 2.70 | 0.48 to 13.82 | +0.9553 |
| 2,000 to below 10,000 | 25/83 | 30.12 | 21.31 to 40.69 | +0.1631 |
| 10,000 to below 50,000 | 59/140 | 42.14 | 34.28 to 50.43 | +0.0280 |
| 50,000 and above | 39/70 | 55.71 | 44.08 to 66.75 | +0.0508 |

The four measured fractions increase. Number also tracks selection, brightness and band coverage. The high-number result is compatible with a 50% mixture. The last two intervals overlap. Neither a monotone production rule nor its cause is identified. Using thresholds 2, 3, 5, 6 and 8 instead gives 313/770, 196/504, 91/225, 73/163 and 38/95. The result is substantial across cuts. **37.58% is a conditional discrepancy fraction.** The denominator is neither all 1,350 pairs nor the 178,883-record table. Even inside the 330, disagreements occur for 38/162 prograde versus 86/168 retrograde. A single random flip probability independent of spin is a poor description.

### 3.2 Forward fit assignment and a withheld part of Table 1

I independently integrated a sunlit sphere on a 24 by 48 latitude/longitude mesh. I tabulated projected Planck radiance at 12 to 34 degrees in 2 degree steps and 130 to 420 K in 2.5 K steps. I used Bond albedo 0.39 pV, emissivity 0.9, solar flux 1,361 W per square meter at 1 au, subsolar temperature proportional to [(1 - 0.39 pV)/(eta r²)]^(1/4), the P2 color corrections at 0.85 times subsolar temperature, and the factor (D/Delta)². Differences cancel the per-band constants. This is a finite-grid approximation to NEATM, with no attempt to reconstruct the original fitter's rejection masks.

The first 15,000 VizieR records give the 618 frozen unique pair matches. The 580 clean opposite-side matches have phase angles 13.57 to 32.77 degrees. For the X plot, subtract from each early-minus-late W3 difference the model difference at the arithmetic mean of the two (D, pV, eta) vectors. Call the residuals x for measured and y for assigned model. I selected abs(x) > 0.15 mag and fitted free slopes and intercepts in each ratio branch.

| Group of 287 | N | Pearson r | Slope | Intercept mag | RMS about signed unit line mag |
|---|---:|---:|---:|---:|---:|
| y/x > +0.25 | 183 | +0.962863 | +0.88273 | -0.00712 | 0.07075 |
| y/x < -0.25 | 97 | -0.963448 | -0.92602 | -0.00076 | 0.07067 |
| Intermediate | 7 | | | | |

Three have abs(y/x) <= 0.10. The central valley is sparse. The axes share the subtracted baseline and the cuts themselves require a given slope sign. The high conditional correlations and opposite slopes support the two assignments. The residuals disprove exact identities. Unit slopes are reference lines in the figure.

For the other test I required the **two predicted** W3 differences to differ by more than 0.15 mag and chose the closer W3,W4 difference vector in Euclidean distance. This is a different 447-object selection. No spin enters the distance. For d = eta(E) - eta(L) I computed half the difference of the prograde and retrograde means with SE equal to half the quadrature sum of their independent mean errors.

| Masiero 2011 assignment | N (prograde / retrograde) | Signed eta contrast | SE | z |
|---|---:|---:|---:|---:|
| As distributed preferred | 294 (187 / 107) | -0.048368 | 0.007213 | -6.706 |
| Reversal preferred | 153 (48 / 105) | +0.081516 | 0.011306 | +7.210 |
| All before reversal | 447 (235 / 212) | -0.008558 | 0.006083 | -1.407 |
| Same objects after reversal | 447 (235 / 212) | -0.046899 | 0.005760 | -8.142 |

The classifier excludes spin and uses the same WISE photometry and model eta that enter the downstream test. The estimated signs reverse and the amplitudes differ. The quoted errors condition on selected labels. Among 128 cases passing both the count and model cuts, 90 favor retention by both, 31 reversal by both, five reversal only by counts and two only by the model. The two methods cannot both be exact.

The 0/61 versus 153/386 split uses `mas_rec_e_first`, the order in VizieR. The different `row1_is_early` field encodes the first epoch selected by Väätäinen's maximum-count rule. Neither establishes native ingestion sequence. Zero in 61 still permits about 4.8% at a one-sided 95% binomial upper limit. Both W1 counts zero yields 123/244 = 50.41% versus 30/203 with some W1. These are rates in the 447 selected by model separation. They must not be mixed into the 330-object count table.

**Beyond the sealed VizieR extract.** I retained 632 additional eligible pairs with both matched record numbers above 15,000. Of 299 large residuals, 149 lie on the positive branch (r = +0.92763), 131 on the negative branch (r = -0.94542) and 19 in between. The separate model-separation cut gives 234 retained (z = -5.754) and 220 reversed (z = +6.137). Reassigning the latter changes the 454-object eta statistic from -0.453 to -5.927. The original extraction limit left these objects out. This is a retrospective extension. The change in fractions matters.

**Outside Väätäinen's object list.** From the live IRSA query I excluded all 14,833 first-epoch numbers. I required exactly two main-belt rows after the B-code, blank stack and blank notes cuts with separation 140 to 210 days. I used the same A-type exposure cache within 15 days of each JD. Of 3,641 pairs, 2,873 have at least three quality frames each. At the same four-count threshold I found 292/652 = 44.79% W3 reversals and, separately, 303/660 = 45.91% using V2 W4 counts. With clean counts the W3 result is 283/625. The four W3 bins give 1/8, 24/61, 66/156 and 201/427.

For the forward comparison I required three clean frames at both epochs, both phases in [12,34] and finite predictions. This leaves 2,831 objects, of which 486 pass both the W3 count and predicted separation cuts. The tests agree on 443/486 (239 retained, 204 reversed). Another 21 favor reversal only by count and 22 only by the two-band model. Among the 225 count reversals the mean absolute W3 residual falls from 0.375 to 0.082 mag on reversal and W4 from 0.306 to 0.105. Among the 261 count agreements the same operation worsens W3 from 0.083 to 0.366 and W4 from 0.095 to 0.303. Selecting on W4 prediction separation and using W4 alone gives 384/450 agreement with the W3 count test. These are different objects sharing the same archive and observing system. The control disfavors arbitrary reassignment or a downstream parser as a global explanation. It supplies no per-object truth labels.

### 3.3 Test the actual V2 fits and the original outcome

**Version substitution matters.** Within the 580 matched pairs, 164 have at least one Mas14 row in V2. This affects 126 of the original 447 model-separated pairs. In 299/1,160 epochs the archived eta differs from the matched 2011 value (136 early and 163 late). For Mas11 rows the diameter and eta agree, with pV differences up to 0.0005 attributable to precision. Using the actual V2 parameters on those same 580 gives 289 large residuals, 184 with r = +0.96837 and 97 with r = -0.96343. The 442 separated fits split 289/153 with z = -7.811/+7.477. Even keeping all 447 original labels and changing only eta gives -7.775/+7.378. The phenomenon survives. Label the original -6.71/+7.21 result specifically as the Masiero 2011 reconstruction.

The [v3 analysis](https://zenodo.org/records/24495908) has 14,591 eligible primary records. Of these 14,580 contribute to the six 5 degree phase bins in [10,40). Inverse-variance combining within-bin afternoon-minus-morning means gives -0.0300716 +/- 0.0030904, z = -9.731. Two thousand within-bin sign permutations gave SD 0.003026. In the 1,486 diagnostic pairs before phase and opposite-side cuts I get median early/late diameter ratio 1.04649 and mean eta difference +0.04418.

For the 1,435 strict pairs, 731 prograde and 704 retrograde, the unsigned early-minus-late eta means are +0.04104 and +0.05180. Their half sum is the large side term +0.04642 +/- 0.00376 (z = +12.35). Their half difference is the original very small spin term. I used the same estimator throughout this table.

| Objects and assignment policy | N | Original eta z | Reassigned eta z |
|---|---:|---:|---:|
| Count contrast at least four, reverse 124 | 330 | -2.567 | -3.929 |
| All original pairs, reverse just those 124 | 1,435 | -1.432 | -1.976 |
| V2 model-separated pairs, reverse 391 | 980 | -1.523 | -10.190 |
| All original pairs, reverse just those 391 | 1,435 | -1.432 | -7.930 |
| All clean pairs, choose the closer V2 model even when ambiguous | 1,328 | -1.632 | -7.704 |

The 1,435-object estimate changes from -0.0053835 +/- 0.0037588 to -0.0302095 +/- 0.0038096 under the separated-model operation. The two early-minus-late group means after it are -0.00374 and +0.05668. An appreciable side component remains. The 980 include 589 retained (372 prograde, 217 retrograde) and 391 reversed (110 prograde, 281 retrograde). A simple attenuation of 1 - 2f assumes independent, homogeneous flips. The observed selection violates that justification. Reusing the outcome in assignment can amplify a signal, and the nominal SE omits assignment errors. This is evidence that misassociation contributes, with **no identified fraction of the original collapse causally explained**.

### 3.4 Direct WISE result on the Ďurech and Hanuš subset

With three clean frames per side and opposite scan signs, 1,328 of the original 1,435 remain (672 prograde, 656 retrograde). I used the independently read optical spin sense and regressed unsigned E minus L differences on spin sign, a constant, log heliocentric distance ratio and phase difference. I subtracted 5 log10 of the observer-distance ratio from each magnitude difference. The spin coefficient gives the signed contrast. Errors are HC1. The unaltered V2 eta contrast on this same subset is -0.0058724 +/- 0.0035989.

| Outcome | Signed effect | SE | z | Prograde z | Retrograde z |
|---|---:|---:|---:|---:|---:|
| W3 mag | -0.119653 | 0.004674 | -25.599 | -7.871 | -10.915 |
| W4 mag | -0.091285 | 0.004128 | -22.114 | -8.277 | -7.110 |
| 100 dln(Tcol sqrt(r)) | +1.18457 | 0.09950 | +11.905 | +4.064 | +5.529 |

This recovers the predicted direction in the author's objects. It changes the quantity, estimator, eligibility and treatment of geometry. Describe it as a new raw-photometry analysis. A claim of recovering the original test would require a fixed, independently validated mapping from each fitted row to its contributing exposures, the original estimator on all 1,435 objects and explicit residual side diagnostics.

## 4. Independent WISE and Gaia measurements

### 4.1 Provenance, photometry and geometry

I read the 20 live [ESA SsoSource Parquet partitions](https://cdn.gea.esac.esa.int/Gaia/gdr4/Solar_system/SsoSource/data/bin=00/SsoSource_00_001.parquet), substituting 00 through 19 in both positions. There were 55,539 non-null spin periods, 55,510 with positive asteroid numbers. Treating the signed 64-bit source IDs as integers and then as decimal strings gave zero ID differences across all 33,228 frozen epochs and 11,620 comparison rows. Periods, pole solutions, flags and available extrapolated magnitudes agree at the six-decimal tolerance. The 2,315 epoch taxonomy nulls are encoded as -1. There are 29,893 distinct numbers and as many distinct source IDs. No duplicate (number,side) was found.

[Cellino et al.](https://arxiv.org/abs/2612.05482v2) encode retrograde sense by a negative period with the pole represented in the northern hemisphere. I used the true axis sign(P) times the unit vector constructed from the stored longitude and latitude. A second longitude reversal would apply the convention twice. The PDF SHA-256 was `efd84b19d7ba53444c8e476fde9c8724614aef31ed5f5a96e547ef62ac7c729b`. I read both [Ďurech and Hanuš spin files](https://zenodo.org/records/22812438) directly, giving the full solutions precedence and retaining solutions consistently above +12 or below -12 degrees including the boundaries. Their SHA-256 values were `160c1f8c69d54e94255ac4439634294f9f8d0421c0a34413f1a9827b4254ba02` and `8239fe3fd241bb8d9747224784926f0892e4806f14852ec013192f14f73db465`. The 1,443 and 11,620 frozen spin signs agreed with those extractions. The optical inversion uses no WISE thermal flux. [The compilation](https://arxiv.org/abs/2610.06082) also uses Gaia DR3, so correlated optical errors can affect the agreement rate.

I independently rebuilt the WISE photometric summaries from the unsealed sibling file `solar_system_biosignatures_goal/run_01/heat/tab.npz`, SHA-256 `690bb0d73ea9bac45d78f95466f3d10944ccc93ab79659af82d743210ec95813`. The offline release begins with aggregates. I did not perform a full new all-sky download or a new image extraction. The eight witness pulls test that cache locally. I used the following reconstruction.

1. Of 841,961 prefiltered entries, 753,589 have type A and 729,554 pass the clean criteria in section 2.2. I parsed numbered designations, rotated the sky directions to ecliptic coordinates, and used the sign of the projected cross product with the solar direction to recover scan side. I verified the stored Sun and observer vectors' norms within 0.00000074 of unity, their implied phase angles within 0.055 degree of the means and the observer directions against the averaged sky directions to about 0.07 degree. These are consistency checks, without a new full Horizons reduction.
2. I inverted blackbody W3-W4 colors on a 4,000-point 90 to 800 K grid with [Wright et al. Table 1](https://arxiv.org/abs/1008.0031) corrections, wavelengths 11.5608 and 22.0883 microns and zero fluxes 31.674 and 8.363 Jy. Define S = Tcol sqrt(r), and E = S / median(S in bin) - 1. The key is 1000 round[ln(r)/0.03] + round[phase/2]. All 133 bins matched counts and medians to rounding. W1 and W2 means require respective frame errors below 0.20 mag.
3. All 33,228 Gaia-matched epoch counts, time ranges, W3/W4 means, frame-averaged S and E, distances and phases matched to the stored precision (maximum allowed absolute deviation 0.000000501). For archive pairs a nearest-JD window of 15 days independently recovered all quality and clean counts, 36,250 and 34,929 frames, plus W3,W4,S,r,Delta and phase means. Windows of 20 or 30 days gave the same counts. Nearest visit without a window changes ten count cells.
4. The offset 0.20237638 mag in `wise_color_offset.json` is an empirical choice. The upstream `heat/ana.py` sets the median S of 7,149 clean A,N,U frames with H < 11 and 2.1 < r < 3.4 to 376 K at 1 au. I obtain 345.481 before and 376.000 after calibration. Its provenance must include that target and selection. With zero offset the primary change remains +0.91759 +/- 0.08975 percent (z = +10.224). A ratio of band fluxes remains sensitive to temperature mixtures and spectral emissivity.

### 4.2 Pair estimator and spectrum

There are 3,335 two-side objects. Requiring at least four clean frames on each side leaves 2,445. Requiring pole latitude above 30 degrees and absolute period below 60 hours leaves 1,613. For every primary object the positive scan is early. Epoch separations range from 155.98 to 195.15 days, median 170.15. The sign of the stored northern pole dotted with the normalized Sun cross observer vector agrees with the side convention at both visits for every primary object. Changing the pole solution where a second one exists (672 primary objects) gives W3 -0.09748, W4 -0.07429 mag and S +0.95389%.

I computed the difference y between the positive and negative scans **before signing by spin**, using m - 5 log10(Delta) for each magnitude. The six design columns were spin sign s, a constant, dln(r), d(phase), d(abs(p dot observer)) and d(abs(p dot Sun)). The coefficient on s equals the intercept when multiplying response and design by s. I used QR least squares and HC1 covariance, multiplying the sum of residual-squared influence outer products by n/(n-k). Every observation in the regression is one asteroid. The constant absorbs a common scan/time offset. This identifies the signed contrast under common nuisance slopes and adequate control of spin-dependent confounding.

| Outcome | N | Estimate | HC1 SE | z | Same four-band N = 154, estimate +/- SE (z) |
|---|---:|---:|---:|---:|---:|
| W1 mag | 224 | +0.001792 | 0.0247645 | +0.072 | -0.009523 +/- 0.026527 (-0.359) |
| W2 mag | 249 | -0.082348 | 0.021054 | -3.911 | -0.076728 +/- 0.021676 (-3.540) |
| W3 mag | 1,613 | -0.097192 | 0.003584 | -27.117 | -0.117657 +/- 0.009742 (-12.078) |
| W4 mag | 1,613 | -0.074083 | 0.003180 | -23.298 | -0.094479 +/- 0.008127 (-11.625) |
| W3-W4 mag | 1,613 | -0.023109 | 0.002165 | -10.675 | -0.023178 +/- 0.003273 (-7.081) |
| 100 dln(mean frame S) | 1,613 | +0.950135 | 0.094202 | +10.086 | +1.016171 +/- 0.141565 (+7.178) |
| 100 dln(S from epoch means) | 1,613 | +0.989125 | 0.092494 | +10.694 | +1.023804 +/- 0.144924 (+7.064) |
| 100 dE | 1,613 | +0.916143 | 0.090278 | +10.148 | +0.984279 +/- 0.149803 (+6.570) |

W1 and W2 each require three valid frames on both sides and means fainter than 8 and 7 mag respectively. W2 mixes reflected and thermal light. The W1 95% normal interval is about [-0.047,+0.050] mag. A matched W1 non-detection constrains an achromatic explanation. It is not proof of exactly zero or of perfect thermal-band calibration. On the 224 W1 objects alone W3 is -0.13311 +/- 0.00864 mag. Color, its temperature inversion and the two fluxes are strongly dependent. Their z values cannot be added.

| Additional fit | N | W3 mag (z) | W4 mag (z) | 100 dln S (z) |
|---|---:|---:|---:|---:|
| All usable pairs | 2,445 | -0.07527 (-20.00) | -0.05904 (-17.66) | +0.6663 (+8.47) |
| Prograde fitted separately | 819 | -0.06258 (-5.91) | -0.05119 (-5.39) | +0.7960 (+2.62) |
| Retrograde fitted separately | 794 | -0.11518 (-12.32) | -0.07346 (-7.45) | +1.3208 (+4.62) |
| Exclude every number in swap audit | 814 | -0.07467 (-13.60) | -0.05793 (-11.96) | +0.6745 (+4.51) |
| W3 > 6 and W4 > 3 at both visits | 1,515 | -0.09500 (-25.25) | -0.07170 (-21.54) | +0.9555 (+9.56) |
| Mean visit eccentricities below 0.10 | 517 | -0.09405 (-14.73) | -0.06870 (-12.83) | +1.0190 (+6.02) |
| Visit spans at most two days | 1,093 | -0.09484 (-21.12) | -0.07146 (-18.05) | +0.9717 (+8.18) |

There are 796 objects shared by the primary and the 1,328-object recovery. Their agreement alone would be a weak replication. The 814-object exclusion is more informative. Both spin groups have the predicted direction. Equal amplitudes are unsupported. The fitted W3 side term is +0.02547 +/- 0.00700 mag (z = +3.64). Allowing all four nuisance slopes to interact with spin yields -0.08888 +/- 0.00706 mag and side term +0.02630 +/- 0.00706. Subtracting a fitted offset from the same data cannot validate parity. Survey date, longitude, brightness selection, apparent aspect and residual photometric systematics remain plausible contributors to amplitude.

### 4.3 Null experiments

I repeated 10,000 spin shuffles per outcome with seeds 20261225 through 20261228 in W3,W4,S,W1 order. With G the five nuisance columns and M their residual projection, P2 uses s' M y divided by n times the variance of s with divisor n. A literal partial regression instead divides by s' M s for each shuffle. I recomputed both. The distinction explains why Fig. 1b has a slightly different W3 estimate from the primary fit.

| Channel | P2 observed | Null SD | Ratio | Two-sided exceedances | Full regression ratio and exceedances |
|---|---:|---:|---:|---:|---:|
| W3 | -0.096814 | 0.004344 | -22.288 | 0 | -22.321, 0 |
| W4 | -0.073794 | 0.003635 | -20.303 | 0 | -20.334, 0 |
| 100 dln S | +0.946435 | 0.097142 | +9.743 | 0 | +9.757, 0 |
| W1 | +0.001773 | 0.024017 | +0.074 | 9,424 | +0.073, 9,430 |

I also restricted shuffles to 192 strata defined by the two seven-day visit bins measured from MJD 55203, 15 degree pole-latitude bin and zero versus positive inversion flag (seed 8617). No absolute exceedances for any of the three thermal quantities in 10,000 draws. Their restricted null means were -0.01637, -0.01167 mag and +0.1814%. Such nonzero centers illustrate why unrestricted exchangeability deserves scrutiny. Clustering scores by the seven early-week groups gives diagnostic ratios -21.57, -22.17 and +10.02. Seven groups cannot calibrate such tails.

The HC1 z values are formal estimate/SE ratios. A permutation ratio is an effect divided by a simulated SD. The smallest plus-one Monte Carlo p here is 1/10,001. Zero hits cannot establish a 22 or 27 sigma tail, control an unspecified search across fronts or exclude a shared systematic.

### 4.4 Period, latitude and spin reliability

The period fits use latitude above 30 degrees (2,183 pairs). The latitude fits use absolute period below 60 hours (1,839 pairs). Each row is a new six-column HC1 fit. Intervals include their lower edge. No object is exactly at 300 hours. Entries give the effect and z in parentheses. Flux and color differences use magnitudes, and the final column uses 100 dln S.

| Period hours | N | Median hours | W3 | W4 | W3-W4 | S change |
|---|---:|---:|---:|---:|---:|---:|
| 0 to 4 | 162 | 3.410 | -0.11830 (-8.03) | -0.07446 (-5.87) | -0.04384 (-5.42) | +1.8345 (+5.10) |
| 4 to 6 | 319 | 4.995 | -0.12249 (-15.15) | -0.08862 (-11.71) | -0.03387 (-7.16) | +1.4356 (+7.10) |
| 6 to 10 | 430 | 7.448 | -0.11024 (-15.93) | -0.08380 (-13.12) | -0.02645 (-6.25) | +1.0687 (+5.76) |
| 10 to 20 | 382 | 13.476 | -0.08445 (-13.42) | -0.06954 (-12.20) | -0.01491 (-3.85) | +0.5788 (+3.46) |
| 20 to 60 | 320 | 30.762 | -0.06023 (-7.41) | -0.05140 (-7.43) | -0.00883 (-1.69) | +0.3832 (+1.69) |
| 60 to 300 | 389 | 138.015 | -0.04222 (-3.30) | -0.03989 (-3.43) | -0.00232 (-0.55) | +0.0673 (+0.37) |
| Above 300 | 181 | 588.854 | -0.03065 (-1.34) | -0.02635 (-1.27) | -0.00430 (-0.60) | +0.1687 (+0.55) |

The broad weakening with longer period is real. W3 and W4 are strongest in the second bin and the last S estimate rises. The 181 slow objects give W3 -0.03065 +/- 0.02280 mag and S +0.1687 +/- 0.3067%. A 95% W3 interval of about [-0.0753,+0.0140] still permits an appreciable lag. The model thermal parameter varies as inverse square root of period at fixed temperature and inertia. A flux contrast need not do so monotonically.

| Pole latitude in degrees | N | Median | W3 | W4 | W3-W4 | S change |
|---|---:|---:|---:|---:|---:|---:|
| 0 to 20 | 123 | 11.381 | -0.00039 (-0.029) | +0.00021 (+0.020) | -0.00060 (-0.054) | +0.0120 (+0.025) |
| 20 to 40 | 232 | 31.157 | -0.04191 (-3.71) | -0.02983 (-3.36) | -0.01208 (-1.86) | +0.5042 (+1.76) |
| 40 to 60 | 392 | 52.004 | -0.06051 (-7.92) | -0.04636 (-6.57) | -0.01415 (-3.22) | +0.5858 (+3.02) |
| 60 to 75 | 408 | 68.275 | -0.11380 (-16.63) | -0.09319 (-15.33) | -0.02061 (-4.60) | +0.8245 (+4.23) |
| 75 to 90 | 684 | 83.671 | -0.11761 (-22.17) | -0.08693 (-18.61) | -0.03067 (-9.54) | +1.2755 (+9.18) |

**The exact sine claim fails its own plot model.** I fit A sin(latitude) through zero by inverse variance at the five medians, as in Fig. 2. W3 gives A = -0.11130 mag, chi-square 21.15/4, p = 0.000295. W4 gives -0.08525, 19.31/4, p = 0.000683. For 100 dln S the analogous test gives A = +1.0792, 5.04/4, p = 0.283. These are formal binned diagnostics with the plotted errors. They reject the stated exact flux law under those assumptions. Object-specific illumination, projection and selection can still produce a latitude trend.

Ecliptic pole latitude, obliquity relative to the orbital normal and observer aspect are different angles. In the 123 low-latitude pairs mean absolute pole dot observer is 0.671 and mean absolute projected cross-product weight is 0.215. In 28 of 123 the simple sign convention disagrees with the full geometry at one or both visits. Keeping the other 95 gives W3 +0.00045 +/- 0.01459. This is a useful low-projection control. Rename it throughout. Calling it a pole-on null is geometrically incorrect.

**Agreement and period quality.** In the 11,620-row frozen comparison the primary-like sign agreement is 7,925/8,434 (93.965%), flags zero 5,484/5,587 (98.156%), periods below four hours 810/919 and periods above 300 hours 636/719 (88.456%). A wider direct numbered robust-pole join has 22,156 matches and gives 14,762/15,850 and 1,255/1,430 for primary-like and slow objects. The frozen comparator is selected. Only 76 of the 181 slow pairs occur in it. The direct optical join covers 84 of 181, with 75 sign agreements and 67 periods agreeing to within 1%. Those 67 give W3 -0.00294 +/- 0.04297 and S +0.232 +/- 0.518%. The 719-object agreement rate cannot be assigned to the 181 slow pairs.

I joined [Chawla's period reliability study](https://arxiv.org/abs/2612.40184) and its [score table](https://zenodo.org/records/25573171) by number. With `p_correct >= 0.8`, 933 primary pairs remain. W3 gives -0.12941 mag (z = -35.28), W4 -0.09639 (z = -26.60) and S +1.3611% (z = +12.43). For the slow pairs the median score is 0.0734, none passes that cut and only 14/181 have zero inversion flags. The score measures period reliability and leaves sign accuracy open. The direct optical agreement in a subset also cautions against interpreting the score literally at very long periods. Treat the slow result as a weak endpoint check.

### 4.5 Disjoint single-side cross-section

I excluded all double objects before requiring four frames and a finite H, leaving 21,595 candidates and 14,448 primary objects. The four counts ordered prograde plus, prograde minus, retrograde plus, retrograde minus are 3,496, 3,687, 3,379 and 3,886. I used 50 times the sum of cell mean E with signs +,-,-,+ and computed SE as 50 times the square root of the sum of the four estimated cell-mean variances.

| Test | Estimate in percent | SE | z |
|---|---:|---:|---:|
| Four cells | +0.74352 | 0.09270 | +8.020 |
| Interaction with controls | +0.87389 | 0.08582 | +10.183 |
| Add longitude harmonics and their spin interactions | +0.89197 | 0.23759 | +3.754 |
| Longitude overlap 150 to below 270 degrees, N = 4,754 | +0.62231 | 0.17456 | +3.565 |
| Period above 300 hours, N = 1,485 | -0.10539 | 0.29160 | -0.361 |
| Latitude below 20 degrees, N = 1,139 | +0.13161 | 0.36879 | +0.357 |

The regression uses 200 E on spin times side, their main effects, a constant, H, log r, phase, log absolute period and two taxonomic indicators. Longitude regressors are first and second sine and cosine harmonics. The 10,000 global spin shuffles at seed 20261225 gave zero exceedances, SD 0.09333% and ratio +7.967. The response is a relative within-bin residual. Survey longitude has a large effect on precision. Separate objects share survey calibration, reference medians and masks.

## 5. Thermophysical model and orbital extrapolation

### 5.1 What the code actually fits

I reconstructed the explicit time step as a tridiagonal matrix plus a surface forcing term, independently projected the visible facets and refit the seven bins. The grid has 24 latitudes, 120 local times, 48 depth nodes and depth step 0.12. I used the ten supplied thermal parameters from 0.05 to 5, 18/32/50 rotations, 233 K reference temperature, emissivity 0.9 and 240 log-spaced trial inertias from 5 to 220 SI. Thermal inertia units are J m^-2 K^-1 s^-1/2. With the released interpolation, median periods, rounding and attenuation, I recover the following values.

| Diagonal objective | Best Gamma | Grid with delta chi-square <= 1 | Minimum chi-square / nominal dof |
|---|---:|---:|---:|
| W3 and W4 | 28.535 | 27.211 to 29.453 | 11.172 / 13 |
| Color temperature | 45.163 | 42.392 to 48.884 | 1.668 / 6 |
| Naive joint objective | 32.388 | 30.885 to 33.430 | 36.040 / 20 |

The arithmetic factor also reproduces. Mean absolute projected geometry is 0.880373. Twice 7,925/8,434 minus one is 0.879298. The product is 0.774110, rounded to 0.7741. Interpreting this as physical dilution assumes a correct comparator, symmetric independent sign errors, a linear projection response and transport of a single factor across period and latitude. The period-bin mean projection ranges from 0.847 to 0.913. Direct sign agreement ranges from 75/84 to 257/266 across bins. The model already uses nonzero subsolar and subobserver latitude. Geometry must be propagated once through the same forward estimator. Simply varying the factor to 1.000, 0.8804 or 0.700 gives flux/color optima 18.61/37.35, 22.86/41.07 or 35.06/48.88. These sensitivity tests illustrate the dependence on assumed calibration.

### 5.2 Physical and numerical checks that block inference

**Depth and time normalization.** For a [standard one-dimensional conduction model](https://arxiv.org/abs/1508.05575), use inward physical depth x, diffusivity kappa, conductivity K, angular frequency omega, dimensionless time tau = omega t and u = T/Tss. Starting from the physical heat equation and balancing surface emission, insolation and inward conduction gives

~~~text
z = x / sqrt(2 kappa / omega)
u_tau = (1/2) u_zz
Gamma = K / sqrt(kappa)
Theta_ss = Gamma sqrt(omega) / (epsilon sigma_SB Tss^3)
u^4 - absorbed_normalized_insolation = (Theta_ss / sqrt(2)) u_z
~~~

In `reproduce_all.py` lines 363-385 the angular time step and interior coefficient 0.5 implement the first two relations. The ghost cell instead sets `u_z = (u^4 - ins) / Th`, and the fitter uses `Th = Theta_ss`. With this depth unit the boundary needs `Th = Theta_ss / sqrt(2)`. Equivalently, using the unscaled boundary coefficient needs unit diffusivity in the dimensionless equation with an appropriate grid and stable time step. As implemented, the continuum response uses sqrt(2) times the intended physical thermal parameter. There is also a time-centering issue. The forcing at each longitude is held across a whole step, and the end state is projected at that same center. With the Sun and observer both at latitude 15 degrees, a 20 degree longitude offset gives a true separation of 19.312 degrees. These differences matter for small phase lags.

**Independent check.** I solved a periodic, semi-infinite, smooth-sphere problem without the P2 depth stencil. On each illuminated latitude I solved

~~~text
u^4 + Theta_ss F^-1[ sqrt(i k) F(u) ] = insolation
~~~

Here k is integer Fourier harmonic, the decaying root has positive real part, and the constant mode has zero conductive flux. Newton iteration used the Fourier conduction operator plus diag(4 u³). Maximum equation residual was below 1e-10 on illuminated rows. I retained the same sky geometry, band treatment, parameter grid, attenuation and diagonal fits. Both 120 by 24 and 240 by 48 time by latitude meshes selected **33.43 flux and 57.27 color** on the trial grid. The finer grid gives chi-square 13.25 and 2.01. The shift exceeds the P2 grid intervals. It changes the lower boundary and time integration as well as normalization, so the numbers are diagnostic and should not be substituted as new measurements.

**Covariance and model scope.** I formed within-bin covariance from the two HC1 coefficient influence vectors on the same objects. Their correlations range from 0.769 to 0.950. With the original P2 model and these 2 by 2 blocks the best flux Gamma becomes **32.905 with chi-square 29.60/13**, formal p = 0.00538. The apparently excellent diagonal fit depends materially on treating correlated residuals as independent. Temperature is derived from these same fluxes. The naive 20-dof calculation double-counts information. A correct analysis would propagate band and calibration covariance through a joint observable model or fit independent observables only.

The disk calculation uses Planck values at two reference wavelengths multiplied by interpolated correction factors, including a low-temperature extension. Calling this exact integration over the instrument responses is too strong. A distribution of shapes, roughness, beaming, emissivity, distances, actual aspects, sampling and period errors can separate color and flux fits. Non-isothermal color temperatures can depend on shape. **Roughness is a possible explanation. The two fitted Gamma values cannot quantify it on their own.** The listed ranges are conditional grid intervals.

### 5.3 Yarkovsky check

I recomputed the scaling for a circular orbit, density 2,000 kg/m³, emissivity 0.9, and maximum absolute cosine of obliquity. For 10 km the assumptions are 2.7 au, Bond albedo 0.05, 8 hours and each nominal Gamma. For 3 and 1 km they are 2.5 au, 0.06, 6 hours and the mean of the two nominal Gamma values. I used da/dt = 2 aT / n with aT = 2 (1 - A) F f(Theta) cos(obliquity) / (3 rho D c), solar irradiance F at the orbit, and f(t) = t / (2 + 2t + t²).

| Case | P2 absolute au/Myr | P2 m/yr | Using Theta_ss directly, au/Myr |
|---|---:|---:|---:|
| 10 km, flux Gamma | 3.8167e-5 | 5.710 | 3.0678e-5 |
| 10 km, color Gamma | 3.4606e-5 | 5.177 | 3.6329e-5 |
| 3 km, mean Gamma | 1.2459e-4 | 18.638 | 1.1853e-4 |
| 1 km, mean Gamma | 3.7376e-4 | 55.914 | 3.5560e-4 |

The published arithmetic and inverse diameter scaling at fixed inputs reproduce. Lines 456-480 use 2 sqrt(2) Theta_ss in f. [Detectability of the Yarkovsky Effect in the Main Belt, equations 1-5](https://iopscience.iop.org/article/10.3847/PSJ/ad0226) uses the subsolar definition directly in this same response function. The right column holds nominal Gamma fixed to isolate the convention. Mixing the temperature conventions even changes the ordering of the two 10 km predictions. Supply a consistent derivation or fix it. These are illustrative maximum projections for the assumed bodies. Actual diurnal drift changes sign with spin obliquity and depends on density, orbit and surface physics. No orbital drift was measured in this experiment.

## 6. Native PNG audit

I inspected all eight panels at native pixel scale in lossless sections, regenerated the PNGs, matched their bytes and checked rendered text extents, legend and annotation bounds, data locations and error-bar segments. Off-axis locator ticks outside the view were excluded from the visible-label assessment. I found no cropped displayed labels, text-on-text collisions or clipped measured intervals. **The numerical annotations agree with the corresponding calculations at displayed precision. I cannot certify zero overlap or endorse all captions.**

| File under `figures/` | Native pixels | Findings and necessary edits |
|---|---:|---|
| `fig1_within_object_multiband_and_nulls.png` | 3660 x 1470 | The W1 to W4 labels +0.1, -3.9, -27.1, -23.3, the 224/1,613/154 counts, both spin rows and +0.95 +/- 0.09% (+10.1) match. The W3 histogram uses -0.0968, SD 0.0043, ratio -22.3 and 0/10,000. The W1 pointer crosses the common-sample error bar and the W2 leader crosses the other marker. Reposition leaders, give W2 N = 249 and distinguish the residual statistic from the fitted coefficient. |
| `fig2_period_obliquity_tpm_scaling.png` | 3600 x 1470 | The 2,183 period objects, Gamma 28.5 curves, slow N = 181 with -1.3/+0.6, the two sine amplitudes -0.111/-0.085 and low-latitude N = 123 with -0.03/+0.02 match. The 88.5% label is for 719 external comparison objects. The annotation covers a reference line. Show the comparator denominator, label the displaced abscissae, replace the exact-law and pole-on language and refit the TPM. |
| `fig3_neowise_v2_epoch_swap_bug.png` | 3600 x 1470 | N = 287 partitions into 183/97/7 with r = +0.963/-0.963. The four bars are 2.7/30.1/42.1/55.7% at N = 37/83/140/70. The eta inset gives -6.7 and +7.2, and the 1,328-object raw inset +11.9 and -25.6. The legend overlays the negative guide, with no hidden point centers found. Some scatter symbols overlap. Use candidate labels, distinguish three selections, show Wilson intervals and restrict the no-spin claim to assignment. |
| `fig4_population_cross_section_and_confounders.png` | 4140 x 1920 | All 17 paired and 12 single-side N and z annotations agree. No edge loss found. Use z instead of a trailing s, print -0.03 instead of -0.0, identify empirical taxonomic groupings, identify the comparison as a scan/spin contrast and label the horizontal scale as 100 times a difference in E. Quote the denominator behind 98.2%. |

For an independent check of Fig. 4, these are my N and signed z values in displayed order, before changing any labels.

~~~text
Paired W3
1613 -27.1    1075 -27.8     361 -20.9    1603 -26.9    1008 -22.7
1301 -26.3     817 -19.9     796 -18.2     490 -13.7     743 -21.7
 228 -10.7    1155 -20.4     131 -12.7     418 -11.0     661 -19.6
 181  -1.3     123  -0.0
Single-side
14448 +8.0   14448 +10.2   14448 +3.8   9565 +7.3   4754 +3.6   7162 +5.8
 7286 +5.6    4891  +5.8    5956 +4.9   1962 +3.4   1485 -0.4   1139 +0.4
~~~

## 7. Scale v1.0 ruling and conditions for a new seal

I applied sections 1 and 2 of the local classification scale, including the weakest indispensable component rule. A grade on one demonstrated proposition does not extend to an attached causal claim.

**Primary S · E2 · [INFRA].** A user deriving geometry-dependent physics from a shared NASA catalog now has a concrete reason to quarantine ambiguous paired dates or verify them against single exposures. This changes use of a reference dataset. The object-excluded test, opposite behavior in the agreement control, independent table distribution, two-epoch witnesses and local adversarial reproduction support that restricted proposition. The relevant anchor is [#1450, Stripe 82](https://github.com/macrogrants/skydex/pull/1450). That case also changed which archive rows could support scientific inference. Its validated transformation was more fully specified. Here I endorse a warning and a test for misassociation. I would reject bulk automated swapping. The precise 124-object truth set and complete causal explanation are at most **E1** hypotheses. The unit-line identities are contradicted. No catalog-wide corrective map has been validated.

**Secondary A · E2 · [PHYS].** The quantitatively measured, signed, two-epoch multiband contrast with matched controls is a publishable physical result. It tests a common mechanism across objects, consistent with the distinction between observed variation and mechanism at [anchor #1472](https://github.com/macrogrants/skydex/pull/1472). The evidence is stronger than an isolated candidate. It does not yet set a reusable physical calibration at class S. Thermal storage is a persuasive interpretation. Exclusive attribution, specific inertias as physical measurements and the proposed roughness explanation remain at most **E1**. The unqualified exact scaling and purity conjunction cannot carry E2.

The archive result takes portfolio precedence under the domain tie rule. The classes cannot be added. More significant coefficients alone do not open S+ and the archive ceiling is S · E3. Separate distribution paths, independently written calculations in this audit and repeated processing of the same spacecraft exposures do not establish another team's replication. **Box 16 remains external pending.** No deployment, external acceptance or independent replication of these exact findings was verified.

### Required before a fresh certification decision

1. **Archive analysis.** Separate count discordance, model assignment, direct V2 eta and raw WISE outcomes in the verdict, report and figures. Freeze the V2 query, object keys, references, exclusion ledger, assignment margins and both candidate assignments. Include known-correct controls and per-object fit membership wherever a confirmed label is claimed. Preserve ambiguity. A fit-member audit showing correct dated associations and reproducing the reversals by filtering alone would overturn the archive interpretation. Seek a native SBN digest match when available. External validation of the specific defect or a verified correction would support E3.
2. **Photometry and spin.** Include a reproducible extraction and aggregation recipe, raw input fingerprints, W1/W2 selection, the empirical 376 K target, vector and spin conventions, missing values and the exact comparison-sample selection. Keep the matched four-band, time-stratified, alternate-pole and period-quality checks. Use fitted sign and size with uncertainties. A calibrated matched analysis removing the spin interaction or showing the same size in reflected light would challenge the lag interpretation. An independent team recovering the specified paired observable and controls can establish E3 for that measurement.
3. **Thermophysics.** Correct the normalization and phase/time treatment, demonstrate convergence against a periodic solution, use per-object geometry and period uncertainty, propagate correlated bands and document the Yarkovsky convention. Otherwise withdraw the quantitative inertia, roughness and typical-drift claims from the certification target. A precise physical inference would require external validation and discriminatory surface models.
4. **Release engineering.** Check the external manifest digest before execution, compare every allowed relative path exactly once, reject all unlisted files and validate unique object/side and consistent signed source keys in both directions. Add the two escaping probes as permanent tests. Make failed dynamic acceptance exit nonzero for automation. Include checks for the claims retained in the verdict. Bind the release narrative to a separate top-level pin, fix the graphics, then run two fresh cold copies and independent negative tests on a new immutable candidate.

The existing seal is reproducible and both narrower findings merit preservation. The two verifier escapes, substitution of a different endpoint for the original test, rejected exact scaling and inconsistent thermal normalization independently preclude release certification as submitted.

VERDICT: ASTRA_NEEDS_FIX
