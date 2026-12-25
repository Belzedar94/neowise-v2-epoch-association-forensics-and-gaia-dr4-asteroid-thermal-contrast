S · E2 · [INFRA] + A · E2 · [PHYS]

# ASTRA_R2 independent referee report for Front 86

**I withhold certification of this seal. Both narrow findings survive.** The primary result warrants quarantining ambiguous paired NEOWISE V2.0 dates pending exposure-level verification. The secondary result is a reproducible, spin-signed afternoon excess in two thermal bands with a bluer W3-W4 color. Neither result requires an exact swap map, a pure thermal spectrum or a calibrated inertia.

The decisive remaining errors are testable. The report calls 261 count agreements known correct, although 22 favor the opposite association photometrically. The verdict calls all 1,613 pairs main-belt asteroids, although nine have other orbital classes. The verdict and figures still overstate monotonicity and purity. The unpinned verifier accepted a locally resealed, sign-reversed W4 headline. Its ID test also accepted two spellings of the same signed integer. **All four specifically requested negative tests did fail closed.** The published external pin protects the original bytes.

| R1 requirement | R2 disposition |
|---|---|
| Section 1.2 and Section 7 item 4, custody | Pin, exact inventory, narrative parity, two isolated runs, old escapes and CLI behavior pass. The inconsistent verdict and numeric ID collision escape local checks. |
| Sections 2 and 3 and Section 7 item 1, archive | The samples, assignments, four-way distinction and intervention warning reproduce. The asserted truth of the agreement controls has no supporting membership audit. |
| Section 4 and Section 7 item 2, photometry | Independent reaggregation, signs, HC1 effects and controls pass. Correct the population label, trend language, comparator recipe and reported null centers. |
| Section 5 and Section 7 item 3, physical model | The withdrawal is adequate. The Fourier normalization, fitted grid indices, band covariance and direct thermal parameter reproduce. Qualify the residual and convergence language. |
| Section 6, graphics | No displayed text collisions, clipped labels or clipped measured intervals. The requested blanket zero-overlap statement is false. Several scientific labels still need correction. |

## 1. Audit perimeter and release custody

I audited `bundle_p2_v2/` on 2026-12-25 UTC. I read [the R1 report](ASTRA_R1_FRONT86_AUDIT.md), [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md), the four bound narratives, both programs, both provenance documents, the color calibration, the V0 receipts and the derived products. I knew the proposed grades and estimates. The added comparisons below are retrospective. I used separate implementations for the scientific checks. Public archive reads ran separately from the isolated release processes. All scratch files were under `D:/tmp_astra_front86_r2/`. I made no edits to either bundle or the four adjacent documents.

I checked the following external SHA-256 before executing copied release code and passed it via `--expected-manifest-sha256` on both clean runs.

~~~text
ae4a8fcbc51f64144181c56c9840444e6c2de53e595bdff9090c23db0740cac7
~~~

Independent enumeration found **27/27** matches, 0 duplicate or case-colliding paths, 0 missing, 0 extra, no symlinks or junctions. The 12 inputs, two programs, five output files, four PNGs and four narratives total 15,997,436 bytes. The 2,665-byte root manifest brings this to **16,000,101 bytes (15.26 MiB)**. The sealed [verdict](bundle_p2_v2/VERDICT.json), [report](bundle_p2_v2/REPORT.md), [red-team audit](bundle_p2_v2/RED_TEAM_AUDIT.md) and [Gate V0](bundle_p2_v2/GATE_V0_REPORT.md) match their top-level copies byte for byte. Six JSON files parse with finite constants and unique keys. All 24 text files pass the prohibited-dash scan.

**R1 custody qualification.** The old manifest retains its R1 digest `521d17d7c1dd6066636f53394526d0ed7249f00d8e722b61bfd3687a25efef9a` and all 17 payloads match. There is also an unlisted `bundle_p2/__pycache__/reproduce_all.cpython-312.pyc`, 119,607 bytes, timestamp 04:12:04 Madrid time, before this audit. R1 recorded zero extras. The original sealed bytes survive. I cannot endorse an unchanged directory inventory or attribute that cache to a particular process. I left it in place. It is absent from v2.

### 1.1 Sequential isolated replays

Windows CPython 3.12.0, NumPy 2.3.5, Matplotlib 3.10.8. Each fresh copy had its own parent narratives, scratch directory and initially empty Matplotlib cache. I disabled user-site packages and bytecode, fixed OpenBLAS and OMP to one thread, set the hash seed to zero and directed proxies to loopback port 9. A startup audit hook rejected every `socket.*` event in the verifier and each fresh child. All 16 deliberate socket-creation probes were denied. No other socket events occurred. This tests the Python execution paths, without a machine-wide firewall claim.

~~~text
python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 ae4a8fcbc51f64144181c56c9840444e6c2de53e595bdff9090c23db0740cac7
~~~

| Copy, in order | Seconds | Exit | Stderr bytes | Empty 1 | Empty 2 | Reused 1 | Built-in tests |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 132.756 | 0 | 0 | 9/9 | 9/9 | 9/9 | 10/10 |
| B | 134.141 | 0 | 0 | 9/9 | 9/9 | 9/9 | 10/10 |

I recorded initial destination file counts of 0, 0, 9 in each copy and compared every regenerated file directly to its sealed bytes before temporary cleanup. **54/54 comparisons passed.** The six ordinary generation children returned 0 with empty stderr. Both full verifier transcripts hash to `0780f29fb4fdedcd59993ba5937374e8eb77db645689fcddd8ebd2db6df2e06f`. I rechecked the copy inventories after execution.

### 1.2 Independent mutations on fresh copies

I exercised the real CLIs, including complete copied trees for the former escapes. I omitted the external pin on local reseals to test the verifier's own consistency checks. Supplying the original digest independently disqualifies every changed manifest.

| Mutation | Observed exit | Reason or behavior |
|---|---:|---|
| Inject only `data/SHA256SUMS.txt` under the original root pin | 1 | Untracked path, verifier line 151 |
| Inject only `data/more/__pycache__/corrupt.cpython-312.pyc` | 1 | Untracked path, line 151 |
| Change only 73, side -1, from `-4284966566` to 82's `-4284966476` and update its local digest | 1 | Local manifest passed. Inconsistent sides for 73, line 253 |
| `reproduce_all.py --skip-figures --tamper-flip-spins` with a separate output directory | 1 | `FAILED_DYNAMIC_ACCEPTANCE_CRITERIA`, W3 z = +27.1, empty stderr |
| Duplicate a manifest row, supply wrong pin, desynchronize top-level report in separate tests | 1 each | Duplicate path, external pin mismatch, narrative mismatch |
| Reseal duplicate (73,+1) or cross-table ID mismatch | 1 each | Key and cross-table checks, lines 247 and 273 |
| One flipped PNG byte, altered manifest digest, missing medians, ordinary extra file | 1 each | Hash or inventory checks |
| Reseal nonfinite JSON or summary W3 = -0.333 | 1 each | Parser or recomputation rejected the change |
| Change just the primary W4 headline sign in both verdict copies and reseal locally | **0** | False pass including all ten built-in tests |
| Give 82 the numeric ID of 73 with a leading zero in both input tables and reseal | **0** | False pass including all ten built-in tests |

The original 73 test produced local manifest SHA-256 `71dd4b8f3e293691481e53d5be763c7d5f62fd78010b8285ac90e31345f32af1`. In the W4 test I changed `headline_metrics.within_object_wise_gaia_dr4.dw4_mag` from -0.074083 to +0.074083. The local manifest was `b13d75a49232427c684e0e28e9106850f9087acd2bf013a456a2055aad880b2f`. The unpinned run took 138.009 s, stderr was empty and 27/27 generated comparisons still passed. The unmodified summary retained negative W4. This is a semantic false acceptance under the documented default command. It does not compromise the supplied pin.

**A second escape defeats numeric uniqueness.** In both `wise_gaia_epoch_aggregates.csv` and `gaia_dh_spin_agreement.csv` I changed the sole row for 82 from `-4284966476` to `-04284966566`. I left 73 as `-4284966566`. The two strings denote the same signed integer. The epoch table retained 29,893 distinct strings but only 29,892 distinct integers. The comparator retained 11,620 strings but only 11,619 integers. Local manifest `77a0e5e0c9932495d52f51052ddcb9c7c413a72c0eaf0b988b38409a9dd71fa7` passed the entire verifier in 138.085 s with empty stderr and 27/27 generated comparisons. Lines 223 to 277 convert to an integer for the range check, then use strings as keys. Require canonical decimal representation and use integers for both reverse maps. Test the collision across and within tables. I found no such collision in the real ESA data or the pinned release.

[verify_offline.py](bundle_p2_v2/verify_offline.py) checks only the primary W3 estimate and one reassigned eta z against the bound verdict. [reproduce_all.py](bundle_p2_v2/reproduce_all.py) lines 2103 to 2159 test several important thresholds, including W4 on the *computed* values. They cannot detect this contradictory verdict. The pin argument is optional and the script has already started when it checks it. Publish the exact pinned command, verify the manifest and program bytes from a trusted launcher before execution, and compare the retained numerical verdict fields against generated results with explicit units and rounding. Add the W4 and numeric ID mutations to the permanent tests.

## 2. Archive chain, version and priority

### 2.1 Sources and selection

The [IRSA V2 field definitions](https://irsa.ipac.caltech.edu/data/WISE/NEOWISE_SB/gator_docs/neowisesbprop_colDescriptions.html) tie mean JD and band counts to observations used for fitting. I repeated the [frozen query](bundle_p2_v2/data/neowise_v2_irsa_query_and_ledger.json) at [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/sync), CSV, MAXREC 250000. A first read timed out. The retry returned HTTP 200.

~~~sql
select * from neowisesbpropv2
where mean_jd < 2455415 and n_w3 >= 3 and n_w4 >= 3
  and asteroid_number > 0
~~~

* The response had **71,138 rows across all types**, including 68,520 main-belt rows. After requiring mainbelt, B in fit code, blank notes and no S stack, 68,250 rows represent 62,837 numbers. The 11,573,662-byte response hashed to `b8d2c65af6699883149dcbc37a18afdb6dc93d8e713cf999f9279b873b45b38a`, identical to R1. The ledger reports a different v2 pull, `93944c53...`. Without that complete byte stream I cannot establish order as the sole difference. I compared the actual selected fields by key.
* I reread [Väätäinen v3](https://zenodo.org/records/24495908), dated 2026-11-24, including the README and code ZIP. Its 337,544 bytes hash to `8184f106d2095d6fa64a4a8bcccac71bfebb9cdcedbc4ed947a90422639669cf`. The `geometry_b1.py` digest matches `78433cf6...`. Line 38 takes the date and counts from one record. I retained the largest N3+N4 with earlier JD breaking ties, then the best remaining visit more than one day away, conditional on the deposited numbers. All 14,833 first and 1,495 second epochs matched uniquely within 0.0001 day, maximum difference 0.000005 day, zero W3/W4 count differences. This rules out a transposition confined to his extraction.
* One second-epoch sign disagreement and eight low weights leave 1,486. Both phases in [10,40) leave 1,475. Removing 40 same-side pairs leaves exactly 1,435. The pre-phase opposite-side set has 1,445 numbers. The 1,443-row audit lacks 283886 and 299252 and includes the ten phase exclusions listed in the ledger. Both the 1,350 quality pairs and the 1,328 clean opposite-side pairs are inside the strict sample.
* Exclusion of **all 14,833** first-epoch numbers, exactly two eligible rows and a 140 to 210 day separation independently recover all 3,641 out-of-sample (OOS) keys. Zero overlap with the excluded list. I found no mismatch in stored IRSA dates, band counts, diameters, visible albedos, eta or references on either paired table, including fit codes and row identifiers where present. The strict 2,870 visits split 2,420 Mas11, 405 Mas14 and 45 Mas12. The OOS 7,282 visits split 7,014, 150 and 118 respectively.
* The [PDS registry](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:neowise_diameters_albedos:data:neowise_mainbelt_csv::2.0) gives 178,883 records, 27,020,306 bytes and MD5 `216a0f62e6aafdde1d8114d41a6b2261`. A normal direct CSV request returned HTTP 403 challenge. I made no bypass attempt. The native SHA-256 `490b9020...` is a deposit lock. The independently tested distribution is IRSA. Fit-member detection lists and the responsible production step remain unresolved.

### 2.2 Dated witnesses and credit

I retrieved [MPC observations](https://data.minorplanetcenter.net/api/get-obs) and counted unique uppercase S lines in 2010 at C51, excluding lowercase continuation lines. Two cone reads succeeded and other cone attempts timed out or failed. A separate exact-designation query of `allsky_4band_p1ba_mch` returned the four witnesses and (183) Istria. Within eight days of each JD the **137/137** quality witness source IDs and all W3 and W4 magnitudes matched the cache. Istria added 23 and 15 exact matches. I also read [Masiero et al. Table 1](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/741/68/table1&-out.max=unlimited&-out.add=recno), 139,480 rows. The first 15,000 reproduce all 618 unique paired count matches and their parameters. Record order is insufficient to date a fit.

| Number | C51 early/late | V2 (N3,N4) early / late | All-Sky available W3, quality, clean early/late | Two-band error as given / reversed, mag |
|---:|---:|---|---|---:|
| 4599 | 7/22 | (19,20) / (5,5) | 7/21, 7/21, 7/21 | 1.695 / 0.229 |
| 4848 | 22/11 | (10,10) / (22,22) | 25/12, 24/12, 24/12 | 0.267 / 0.077 |
| 7342 | 14/26 | (25,25) / (14,14) | 14/27, 14/27, 14/25 | 0.566 / 0.085 |
| 8016 | 10/20 | (20,19) / (10,9) | 11/26, 7/25, 7/25 | 0.541 / 0.177 |

These selected cases support an association warning. Astrometric submissions, association records and fitted detections can differ. The cases cannot calibrate a prevalence or certify each reversal.

**Gate V0 branch 2 stands.** The [receipts](bundle_p2_v2/data/gate_v0_receipts.json) contain 25 successful status fields, 8 arXiv, 4 Crossref, 6 OpenAlex, 5 Zenodo and 2 SkyDex, with **0 HTTP 429** in this freeze. The retried thermal-inertia query has one lunar hit. This assesses the stored search, without repeating R1's complete repository sweep or asserting exhaustive priority. [MacLennan and Emery (2019)](https://arxiv.org/abs/1811.02849) used pre/post-opposition WISE data to probe the physics. Väätäinen has priority for the population test and the weak paired result. `ICARUS-D-26-00687` is **in revision** in the [v3 record](https://zenodo.org/records/24495908). The preregistered statistic stood with qualified interpretation. The earlier inertia inference was withdrawn. Of 14,591 eligible primaries, 14,580 enter six phase bins. I recover -0.0300716 +/- 0.0030904, z = -9.731.

## 3. Four distinct archive conclusions

### 3.1 Conditional discordance

For early minus late W3 counts, the correlation between V2 and quality All-Sky is +0.143005 for the 1,350 pairs with at least three quality frames each visit. Both absolute differences at least four give **124/330 = 37.58%**, Wilson 95% **32.52% to 42.92%**, conditional r = +0.18481. Discordance is 38/162 prograde versus 86/168 retrograde. A homogeneous independent flip rate is dubious.

| Number | Discordant / selected | Percent | Wilson 95% in percent |
|---|---:|---:|---:|
| Below 2,000 | 1/37 | 2.70 | 0.48 to 13.82 |
| 2,000 to below 10,000 | 25/83 | 30.12 | 21.31 to 40.69 |
| 10,000 to below 50,000 | 59/140 | 42.14 | 34.28 to 50.42 |
| 50,000 and above | 39/70 | 55.71 | 44.08 to 66.75 |

The third upper bound is 50.424918%. The generated CSV correctly rounds to 50.42%, while the verdict and report inherited 50.43% from R1. I correct my R1 rounding here. Thresholds 2, 3, 5, 6 and 8 give 313/770, 196/504, 91/225, 73/163 and 38/95. These conditional fractions do not estimate a catalog-wide swap rate.

### 3.2 Forward assignment and fixed-outcome eta checks

I independently integrated a sunlit sphere with Bond albedo 0.39 pV, emissivity 0.9, irradiance 1,361 W/m² at 1 au, projected Planck radiance and corrections at 0.85 Tss. I interpolated the 24 by 48 mesh on the specified phase and temperature grid. I compared observed early-minus-late W3,W4 to both predictions in Euclidean magnitude distance. The W3 separation cut concerns the two predictions. No spin enters the assignment. Spin enters the eta statistic, half the difference of the prograde and retrograde mean early-minus-late eta, with half the quadrature sum of their mean errors.

**Masiero 2011 reconstruction.** On 580 clean matches I subtracted the same mean-parameter baseline from observation and prediction. The cut on absolute observed residual above 0.15 mag gives 287, split 183/97/7 at ratios above +0.25, below -0.25 and intermediate. I get r = +0.962863/-0.963448, slopes +0.88273/-0.92602 and unit-line RMS 0.07075/0.07067 mag. The different predicted-separation cut above 0.15 gives 447, with 294 retention preferences at z = **-6.706** and 153 reversals at **+7.210**. Combined z changes from -1.407 to -8.142. Among 128 passing both count and model cuts, 90 agree on retention and 31 on reversal. Seven disagree.

**Actual V2.** Of the 580, 164 have a Mas14 reference and 299 of 1,160 eta values differ from Masiero 2011. The V2 model gives 442 separated on these objects, split 289/153 at -7.811/+7.477. The full V2 results follow.

| Policy | N | Original z | Reassigned z |
|---|---:|---:|---:|
| Reverse 124 count disagreements in selected sample | 330 | -2.567 | -3.929 |
| Same 124 across strict sample | 1,435 | -1.432 | -1.976 |
| Reverse 391 model preferences among separated pairs | 980 | -1.523 | -10.190 |
| Same 391 across strict sample | 1,435 | -1.432 | -7.930 |
| Choose closer fit on every clean pair | 1,328 | -1.632 | -7.704 |

Across 731 prograde and 704 retrograde objects the 391 operation changes -0.0053835 +/- 0.0037588 to -0.0302095 +/- 0.0038096. The side term falls from +0.04642 to +0.02647, still z = +6.95. The separated 589 retained and 391 reversed have prograde/retrograde counts 372/217 and 110/281. My 64 by 128 midpoint integration selected the same 391. One strict clean early phase, 34.70765 degrees for 18640, is clipped by the 34 degree lookup ceiling. It misses the separation cut. Reuse of the same photometry and model parameters in assignment leaves these conditional errors optimistic for causal inference.

**OOS control.** The 3,641 pairs yield 2,873 quality pairs. W3 gives **292/652 = 44.79%** (Wilson 41.01% to 48.62%), W4 gives 303/660 = 45.91% (42.14% to 49.72%), and clean W3 gives 283/625. Both bands use the same quality-frame comparator. Of 2,831 clean in-range pairs, 486 pass both W3 cuts. I obtained the following classifications.

| Count sign | Model retains | Model reverses | Mean absolute W3 residual, original to reversed | W4, same order |
|---|---:|---:|---:|---:|
| Agrees | 239 | 22 | 0.083 to 0.366 | 0.095 to 0.303 |
| Disagrees | 21 | 204 | 0.375 to 0.082 | 0.306 to 0.105 |

**443/486 = 91.15% agreement** is strong internal consistency. A W4-only separation and prediction test agrees with W3 counts on 384/450. `REPORT.md` lines 20 and 88 and `reproduce_all.py` line 1329 promote the first row to known correct, also in [results_summary.json](bundle_p2_v2/outputs/results_summary.json). For 25580 the V2 and quality W3 counts are 15/8 and 11/7, yet the two-band error falls from 1.11874 to 0.13699 mag after reversal. Neither assignment has a fit-member truth label. Use **count-agreement controls** throughout. OOS here means held apart by object from Väätäinen and shares the survey and reduction.

### 3.3 New photometric endpoint

On 1,328 clean opposite-side pairs with Ďurech and Hanuš signs I used unsigned early-minus-late measurements and fitted spin, constant, log distance ratio and phase difference with HC1. I removed 5 log10(observer distance) from each magnitude. The eta test on those objects remains z = -1.632 before any reassignment.

| New observable | Estimate +/- SE | z |
|---|---:|---:|
| W3 mag | -0.119653 +/- 0.004674 | -25.599 |
| W4 mag | -0.091285 +/- 0.004128 | -22.114 |
| 100 dln S | +1.18457 +/- 0.09950 | +11.905 |

The release now separates this measurement from the original eta statistic. Eligibility, outcome, geometry model and estimator all change.

### 3.4 Operational guidance

**Quarantine ambiguous paired dates or verify against individual exposures. Reject bulk swapping.** The [candidate table](bundle_p2_v2/outputs/neowise_v2_candidate_assignments.csv) covers all 1,435 keys, with both errors and predicted separation on 1,328, blank model fields on 107, 371 insufficient-margin labels and 17 conflicts. My errors and separations match within 0.00005 mag. The diagnostic 391 include six count/model conflicts. Five separated cases have absolute differences between fit errors below 0.01 mag. For 70548 the predicted separation is 0.1509 but the two errors are 0.1398 and 0.1394. Retain the candidate qualification. The producing pipeline step, individual truth labels and fraction of the paired collapse explained remain at most E1.

## 4. Photometry, spin and competing explanations

### 4.1 Independent reconstruction

The [upstream manifest](bundle_p2_v2/data/upstream_provenance_manifest.json) correctly describes the boundary of the offline computation. It starts with filtered, aggregated archive values. I additionally used the upstream caches under `solar_system_biosignatures_goal/run_01/` and checked their sizes and SHA-256 values.

| File | Bytes | SHA-256 |
|---|---:|---|
| `heat/tab.npz` | 316,583,090 | `690bb0d73ea9bac45d78f95466f3d10944ccc93ab79659af82d743210ec95813` |
| `lamp/src.parquet` | 25,532,168 | `7839930ab9cefdd631571d0d2eb26253f06f7cc1bbd330b90ce6a0bf70342048` |

* The local extraction in `heat/get3.py` uses two-day slices in MJD [55203,55421). All 841,961 cached rows already satisfy 0 < e3 < 0.15, 0 < e4 < 0.20 and 0 <= mconf < 5. Type A gives 753,589. Requiring n = 1, W3 > 4 and W4 > 0 leaves 729,554. I decoded the packed numbers, rotated RA and Dec to ecliptic coordinates with obliquity 23.4393 degrees and used the projected Sun and observer directions to assign the side. I grouped by number and side, retaining W1 or W2 for its own mean when its error was below 0.20.
* I inverted W3-W4 on a logarithmic 4,000-point 90 to 800 K grid with [Wright et al., Table 1](https://arxiv.org/pdf/1008.0031) and the frozen photometric conventions. The 7,149 clean A,N,U frames with H < 11 and 2.1 < r < 3.4 au yield median `S = T_col sqrt(r)` of 345.48055 K. Bisection reproduces the subtracted 0.20237638 mag offset that imposes 376.000 K. This is an empirical target. All 133 clean A normalization bins keyed by `1000 round(ln(r)/0.03) + round(phase/2)` matched in size and median to within 0.000000481 K. I formed `E = S/median_bin(S) - 1` per frame.
* The rejoin recovered all 33,228 keys. Frame and band counts, means, uncertainties where given, S, E, MJD and extrema, distances, phase, H, eccentricity, confusion and missingness match within 0.000000501 in stored units. The same check against all three archive tables recovers counts and available means within 15 days of each JD. For the 1,443 audit rows this yields 36,250 quality and 34,929 clean frames. Extending to 20 or 30 days adds none. The fresh witness reads in Section 2 test a subset of the cache. I did not repeat the entire exposure download or perform image-level recalibration.
* I checked all 20 [ESA SsoSource partitions](https://cdn.gea.esac.esa.int/Gaia/gdr4/Solar_system/SsoSource/data/bin=00/SsoSource_00_001.parquet), bins 00 through 19. There are 55,539 non-null periods, 55,510 with positive number. There were no mismatches at frozen precision for available IDs and parameters, including periods, pole solutions, flags, taxonomy and extrapolated magnitude. There are 29,893 distinct numbers and 29,893 distinct signed 64-bit source IDs with unique side keys. The 11,620 comparison rows agree. The 2,315 null taxonomy rows are encoded as -1. Empty optional cells are handled separately. S-like, C-like and X-like are empirical code groups.
* Per [Cellino et al.](https://arxiv.org/html/2612.05482v2), the physical axis is the northern pole vector multiplied by the period sign. A second longitude flip would double-apply the convention. The [version history](https://arxiv.org/abs/2612.05482v2) dates v2 to December 4, 2026. December 3 refers to v1.

The maximum unit-vector norm error was 0.000000767. Normalized mean sky directions agree with observer directions within 0.000052 degrees. The angle between stored Sun and observer vectors agrees with mean phase to 0.053924 degrees on the primary sample. The bound does **not** apply globally. Thirteen epochs exceed 0.055 degrees, worst 7.16234 degrees for (1864,+1), spanning 100.78 days. The angle of mean vectors need not equal mean angle. This qualifies the scope of my R1 check. I did not validate all epochs with independent ephemerides. The manifest's claim of verbatim completeness goes too far. Include the frame query, time range, coordinate and ephemeris recipe for `sx,sy,sz,ox,oy,oz`, vector averaging and the actual comparator selection below.

### 4.2 Population and signed estimates

Of 3,335 two-sided objects, 2,445 have at least four clean frames each side. Pole latitude above 30 degrees and absolute period below 60 h leave 1,613, comprising 819 prograde and 794 retrograde. The + visit always precedes the - visit by 155.978 to 195.149 days, median 170.149. All 1,613 have both projected signs consistent with the three-dimensional pole and the Sun cross observer direction. Date and side are therefore confounded. Identification relies on spin reversal across objects.

**Correct the population in `VERDICT.json` line 15.** I joined [JPL SBDB classes](https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html) using a [numbered-asteroid query](https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=pdes,class,a&sb-kind=a&sb-ns=n&full-prec=true) with 895,910 rows, SHA-256 `868e1102879b03c6323b6bab99ce7d3d5e22a1292ba066723a846e1b99eeff12`. There are 1,477 MBA, 120 OMB and 7 IMB. Seven Mars crossers (1310, 2204, 6042, 6261, 30856, 41223, 176871), Apollo 1685 and Amor 1980 account for the remainder. The sample is 1,613 numbered asteroids dominated by belt objects. The 1,435 and 3,641 archive samples are entirely in the three belt classes.

I used a pseudoinverse for OLS and cross-products of per-object coefficient influences with HC1 factor n/(n-k). Regress the + minus - observable on spin sign, intercept, differences of log heliocentric distance, phase, absolute pole-observer projection and absolute pole-Sun projection. Magnitudes are reduced by 5 log10(observer distance). The spin coefficient measures the afternoon minus morning contrast. A negative magnitude means brighter afternoon.

| Outcome | N | Coefficient +/- HC1 SE | z | Same four bands, N = 154, coefficient (z) |
|---|---:|---:|---:|---:|
| W1 mag | 224 | +0.001792 +/- 0.024764 | +0.072 | -0.009523 (-0.359) |
| W2 mag | 249 | -0.082348 +/- 0.021054 | -3.911 | -0.076728 (-3.540) |
| W3 mag | 1,613 | -0.097192 +/- 0.003584 | -27.117 | -0.117657 (-12.078) |
| W4 mag | 1,613 | -0.074083 +/- 0.003180 | -23.298 | -0.094479 (-11.625) |
| W3-W4 mag | 1,613 | -0.023109 +/- 0.002165 | -10.675 | -0.023178 (-7.081) |
| 100 dln S, frame means | 1,613 | +0.950135 +/- 0.094202 | +10.086 | +1.016171 (+7.178) |

W1 and W2 require at least three eligible frames per side and both means fainter than 8 and 7 mag respectively. The W1 normal 95% interval is -0.04675 to +0.05033 mag. A direct, correlated W3 minus W1 contrast gives -0.134906 +/- 0.026541 mag on 224 (z = -5.083) and -0.108134 +/- 0.029598 on 154 (z = -3.653). This rejects an equal achromatic response in these subsets. It leaves room for mixed contributions. The thermal color and derived temperatures share the W3 and W4 measurements.

Reversing the order of averaging and color conversion gives +0.989125 (z = +10.694). Removing the color offset entirely gives +0.917591 +/- 0.089749 (z = +10.224) from frames and +0.957595 (z = +10.662) from mean magnitudes. The normalized 100 dE result is +0.916143 (z = +10.148). The imposed 376 K target is unnecessary for the sign.

### 4.3 Stress tests and overlap

| Subset or change | N | W3 mag (z) | W4 mag (z) | 100 dln S (z) |
|---|---:|---:|---:|---:|
| Prograde | 819 | -0.062577 (-5.91) | -0.051189 (-5.39) | +0.796 (+2.62) |
| Retrograde, oriented | 794 | -0.115176 (-12.32) | -0.073456 (-7.45) | +1.321 (+4.62) |
| Substitute 672 alternate poles | 1,613 | -0.097484 (-27.20) | -0.074288 (-23.38) | +0.954 (+10.10) |
| Chawla p_correct >= 0.8 | 933 | -0.129408 (-35.28) | -0.096395 (-26.60) | +1.361 (+12.43) |
| Exclude original swap audit | 814 | -0.074674 (-13.60) | -0.057933 (-11.96) | +0.675 (+4.51) |
| Exclude all three paired archive tables | 220 | -0.090081 (-8.71) | -0.076412 (-7.90) | +0.505 (+1.77) |
| JPL MBA, IMB, OMB only | 1,604 | -0.096868 (-26.98) | -0.073722 (-23.18) | +0.954 (+10.08) |

The fitted W3 side term is +0.025466 +/- 0.007002 mag (z = +3.64). Interacting all four geometry slopes with spin leaves -0.088877 +/- 0.007063 mag (z = -12.58). Requiring the three belt classes and 2.1 <= a <= 3.3 au retains 1,569 and W3 z = -26.68. I verified all 25 rows in the [paired sensitivity table](bundle_p2_v2/outputs/confounder_battery_paired.csv) including N, all three coefficients, errors and z at the printed precision.

**Separate the sample sizes in the [red-team table](bundle_p2_v2/RED_TEAM_AUDIT.md).** Row R1 couples a four-band measurement to 814 disjoint objects. After exclusion, 61 pass W1, 81 pass W2 and only **44** pass both, compared with 154 before exclusion. Row R5 also has 12 unescaped pipe characters where the five-column table expects six. Escape the absolute-value symbols so the rejection survives Markdown table rendering.

There are 796 matches to the 1,328 and 799 to the 1,443. The **814 are disjoint from the specified swap audit**. Of these, 594 occur in the new OOS set. In my stronger exclusion the two flux signals persist, but +0.505 +/- 0.286 for 100 dln S is individually inconclusive. This extra exclusion tests reuse of objects. None of the exclusions removes dependence on WISE calibration.

### 4.4 Randomization and the single-side control

I regenerated 10,000 global shuffles per observable, seeds 20261225 through 20261228. Keeping the original spin variance after residualizing just the outcome gives W3 -0.096814, SD 0.004344, ratio -22.288. Residualizing spin as well in every draw gives -0.097192, SD 0.004354, ratio -22.321. Analogous ratios are -20.303/-20.334 for W4, +9.743/+9.757 for S and +0.074/+0.073 for W1. Absolute exceedances were zero for all three thermal observables and 9,424 and 9,430 respectively for W1.

For seed 8617, joint visit weeks from MJD 55203, 15-degree latitude bins and flag status give 192 strata with 1,507 objects in mixed-sign groups. I reran the full partial coefficients. W3, W4 and 100 dln S all give **0/10,000**. Their restricted means are **-0.01645828, -0.01172822, +0.18289088** respectively. `REPORT.md` line 125 gives -0.01643, -0.01173, +0.1814. Correct the first and third to the actual seeded run. The nonzero centers matter. The plus-one simulation floor is 1/10,001. These counts do not directly measure the extreme tails of a Gaussian or establish exchangeability within every cell.

I recovered 21,595 eligible single-side objects, 14,448 after the primary period and latitude cuts, none in the paired sample. The spin/side cells ++,+-,-+,-- contain 3,496, 3,687, 3,379 and 3,886. Fifty times the signed sum of the four E means gives **+0.743517 +/- 0.092704** (z = +8.020), permutation SD 0.093329 and 0/10,000 exceedances. The covariate estimate is +0.873887 (z = +10.183). Adding longitude harmonics and their spin interactions leaves +0.891975 +/- 0.237593 (z = +3.754). Longitude overlap [150,270) gives +0.62231 on 4,754 (z = +3.565). The loss of precision is informative about scan geometry. This is a separate cross-sectional scan/spin contrast.

### 4.5 Latitude, period and spin reliability

**The exact sine claim is rejected as requested.** I refitted the five bin coefficients for 1,839 pairs with absolute period below 60 h, N = 123, 232, 392, 408 and 684. With the released rounded medians and inverse variances, one amplitude through the origin leaves four degrees of freedom. I evaluated the survival function as `(1 + chi2/2) exp(-chi2/2)`.

| Observable | Amplitude | chi2 | p |
|---|---:|---:|---:|
| W3 | -0.11129 | 21.147 | 0.00029612 |
| W4 | -0.08525 | 19.308 | 0.00068362 |
| 100 dln S | +1.0792 | 5.045 | 0.28272 |

At full precision the first two p values are 0.00029547 and 0.00068263. This tests the reported magnitude coefficients at bin medians. It does not exclude every geometric model containing a sine factor. The renamed **low-projection control** is justified. The old name appears as history. Mean absolute pole-observer dot product is 0.67143 and mean absolute projection on the scattering-plane normal is 0.21517. I get W3 -0.000390 +/- 0.013634 (z = -0.029) and W4 +0.000214 +/- 0.010756 (z = +0.020). For the 95 fully sign-consistent pairs W3 is +0.000453 +/- 0.014591 (z = +0.031).

**The blanket monotonicity claim fails descriptively.** The five W3 latitude estimates strengthen monotonically. W4 weakens from -0.093193 to -0.086931 mag in the last step. From 4 to 6 h to below 4 h, W3 weakens from -0.122487 to -0.118301 and W4 from -0.088622 to -0.074458. This does not establish a significant reversal. Say that the contrast generally grows with pole latitude and shorter period. At periods above 300 h, N = 181, W3 is -0.030647 +/- 0.022803 (z = -1.344) and 100 dln S is +0.168735 +/- 0.306741 (z = +0.550). The W3 interval still permits about -0.075 mag.

I verified both [Ďurech and Hanuš data files](https://zenodo.org/records/22812438) against their full recorded hashes. The deposit describes 21,763 full solutions. I count 21,758 distinct numbered primary records with 27 fields, plus 13,583 continuation records. State the parsed count separately from the description. There are 9,436 partial solutions. With full solutions taking precedence and all poles at or beyond +12 degrees or all at or below -12 degrees, I recover 29,856 robust signs. Gaia DR3 photometry contributes to this comparison, limiting independence.

* The [frozen comparator](bundle_p2_v2/data/gaia_dh_spin_agreement.csv) gives **7,925/8,434** primary-like agreements, **5,484/5,587** with zero flags and **636/719 = 88.46%** above 300 h and 30 degrees. Only 76 of the 181 WISE slow pairs occur in the 719. The direct optical join yields 84 of 181, with 75 sign agreements and 67 period agreements within 1%. Those 67 give W3 -0.002942 +/- 0.042971 mag.
* The manifest gives the outcomes of selection. A direct numbered Gaia join to robust signs yields 22,156, with 1,255/1,430 agreements in the slow group. To reproduce the actual 11,620 keys I intersected Väätäinen v3 first-epoch `agree = 1` and `w >= 0.30` with numbered Gaia spins (11,980), required a frozen clean epoch within 15 days of the first JD (11,598), then also admitted members of the 1,443 audit from those 11,980 (22 more). Keys and weights match. Windows of 5, 8, 10, 20 and 30 days give the same keys. This is a working reconstruction. The original implementation cannot be uniquely inferred. Publish the exact procedure.
* The [Chawla reliability ZIP](https://zenodo.org/records/25573171) matches the pinned 24,134,431 bytes and SHA-256. I recovered 29,884 matching scores from 55,488 records. The 933-object high-score result in Section 4.3 holds. For the slow bin the median score is 0.073364, 0/181 clear 0.8 and 14/181 have zero inversion flags. The score concerns period reliability. It does not certify spin sense or identify the cause of the period trend.

## 5. Illustrative thermophysics and orbital scaling

**The R1 withdrawal option is satisfied.** The verdict, report and machine output explicitly remove quantitative inertia, roughness attribution and typical or measured orbital drift from E2. The normalization error is repaired. The numerical qualification below concerns the remaining illustrative claims.

### 5.1 Independent periodic solution

I solved `u^4 + Theta_ss F^-1[sqrt(i k) F(u)] = max(0, n dot s)` with a separate full complex FFT, real Nyquist contribution, a circulant Jacobian plus the radiation derivative, positivity damping and a constant mean-power initial condition. I used zero for permanently dark rows. There is no explicit time-step lag. With emissivity 0.9, Tss = 233 K and both latitudes 15 degrees, an exact 20-degree phase requires longitude separation 20.71317 degrees. Setting longitude separation to 20 degrees gives phase 19.312 degrees.

| Check | 120 x 24 | 240 x 48 |
|---|---:|---:|
| Release maximum reported equation residual | 8.832e-13 | 9.798e-13 |
| Independent maximum including zero dark rows | 1.745e-13 | 1.973e-13 |
| W3,W4 joint Gamma, full covariance | 36.18 | 36.18 |
| Joint chi2, 13 degrees of freedom | 43.39 | 43.43 |
| Diagonal reference Gamma, chi2 | 30.89, 14.29 | 30.89, 14.30 |
| Color Gamma, chi2 on 6 degrees of freedom | 56.37, 1.83 | 56.37, 1.83 |

The published **residual below 1e-12 holds for the solved rows**. Lines 542 to 544 of `reproduce_all.py` skip two and four permanently dark latitude rings respectively, store u = 0.02 and omit them from the maximum. A constant has zero conductive derivative. Its dark residual is `0.02^4 = 1.6e-7`. These rings have zero visibility at the adopted geometry, so the disk calculation is unchanged. Set u to zero there and include them in the residual, or explicitly label the restricted norm.

The chosen Gamma grid indices agree, with maximum changes across ten thermal-parameter nodes of 0.0000291 mag W3, 0.0000267 mag W4 and 0.00000733 in dln T. Lines 706 to 710 compare two fitted grid values and require residuals below 1e-10. This establishes numerical stability at the displayed sampling. The phrase **exact grid convergence** overstates it. Report the observable changes and enforce the claimed tolerance.

### 5.2 Band correlation and model adequacy

The seven period bins contain 162, 319, 430, 382, 320, 389 and 181 pairs, totaling 2,183. The independently calculated HC1 W3,W4 influence correlations are 0.8359, 0.8196, 0.8009, 0.7956, 0.7690, 0.9451 and 0.9501. I whitened the two residuals per bin with the Cholesky factor of each 2 x 2 matrix and scanned 240 logarithmic Gamma values from 5 to 220 SI. Results above use attenuation 0.7741. The old 20-degree longitude benchmark gives 33.43 diagonal, 39.17 covariance and 57.27 color. The additional color statistic uses the same bands and supplies no independent third flux channel.

The covariance fit is poor at 43.43/13. At attenuation 1 the flux and color scales move to 22.50 and 45.88. The model fixes geometry and attenuation and does not integrate individual period uncertainties. A calibrated inference would require those steps and discriminatory surface models. Nothing here identifies a unique material parameter or establishes roughness.

### 5.3 Orbital scaling

I reproduced the direct subsolar convention in [PSJ ad0226, equations 1 to 5](https://doi.org/10.3847/PSJ/ad0226), `Theta_ss = Gamma sqrt(2 pi/P)/(epsilon sigma Tss^3)` and `f = Theta_ss/(2 + 2 Theta_ss + Theta_ss^2)`. The extra factor from R1 is gone. For circular orbits, density 2,000 kg/m³ and unit absolute cosine of obliquity, I obtain the following absolute rates.

* At 10 km, 2.7 au, Bond albedo 0.05 and 8 h, the two scales give 3.39216e-5 and 3.78784e-5 au/Myr, about 5.075 and 5.667 m/yr.
* At 3 and 1 km, 2.5 au, albedo 0.06 and 6 h, the mean of the two Gamma scales gives 1.26298e-4 and 3.78894e-4 au/Myr respectively.

Call this maximum absolute **diurnal projection**. Obliquities 0 and 180 degrees have opposite signs. The calculation measures no orbit change.

## 6. Native PNG audit

I inspected all pixels in 24 overlapping lossless sections at 1:1, covering all eight panels. I instrumented a 300 dpi Matplotlib redraw. Each file matched its original bytes. I excluded off-axis ticks that the renderer never draws, checked visible text boxes, legends, annotation paths, data positions and interval segments and compared plotted numbers to my fits. Across **201 text boxes and 67 measured intervals** I found zero text-on-text collisions, cropped displayed labels or clipped measured intervals. I cannot certify zero overlap of all marks. The following pixel coordinates use the top-left origin.

### [Figure 1. Multiband and shuffles](bundle_p2_v2/figures/fig1_within_object_multiband_and_nulls.png)

**3720 x 1500, 39 text boxes, 8 intervals.** The W1 and W2 leaders now clear the other points and intervals. The legend gives 224, 249, 1,613 and 154, with offsets labeled. The spin rows, +0.95 +/- 0.09%, histogram statistic -0.0968, SD 0.0043 and ratio -22.3 are correct. The coefficient -0.0972 is separate. The restricted mean displays correctly at -0.0165.

The blue connecting line still crosses the orange W1 and W2 intervals near x = 541 and 723. Removing that line would also avoid joining different samples as a continuous spectrum. **Replace “Pure thermal emission”** (line 1563) with “Thermal-dominated bands”. The W1 comparison cannot establish purity.

### [Figure 2. Period, latitude and thermophysics](bundle_p2_v2/figures/fig2_period_obliquity_tpm_scaling.png)

**3720 x 1500, 42 text boxes, 24 intervals.** The 2,183 period objects, illustrative 36.2 SI curves, 43.4/13, displaced abscissae of +/-4% and +/-1.2 degrees, and the 181 slow endpoint with -1.3/+0.6 agree. Both 636/719 and 76/181 appear. The latitude panel identifies the rejected sine references and the 123 and 95 low-projection counts with the correct signed z values.

The slow box clears the zero line. Its leader crosses that line near (1551,477), and the markers near 138 h touch. These are minor graphical intersections. “Monotonic” in panel b is too broad for W4. Label the temperature statistic as 100 dln S wherever the plotted z refers to the distance-scaled color proxy.

### [Figure 3. Archive forensics](bundle_p2_v2/figures/fig3_neowise_v2_epoch_swap_bug.png)

**3720 x 1530, 41 text boxes, 4 intervals.** The legend clears both diagonal guides. The two branches are labeled candidates with slopes and correlations. The 183/97/7 partition, 287 observed-residual selection, 330 count selection and 447 prediction selection are distinguished. The four Wilson bars agree. The inset separates the actual V2 1,435 and 980 tests, OOS comparison and new 1,328 result. Spin blindness is restricted to assignment.

The legend still spans part of the vertical zero guide. Of the 183 blue circles, **538 distinct pairs** have centers closer than their 18.63 pixel diameter. The nearest centers are 0.65 pixel apart. The closest orange centers are 0.55 pixel apart. No literal zero-overlap reading survives. For this density, use a density inset or smaller transparent markers and explicitly allow data overplotting. The title promises four diagnostics but the inset numbers only 1 through 3. Add the operational instruction to quarantine ambiguous dates and reject bulk swaps. Label the raw temperature endpoint as S here too.

### [Figure 4. Subgroups and cross-section](bundle_p2_v2/figures/fig4_population_cross_section_and_confounders.png)

**4380 x 2040, 79 text boxes, 31 intervals.** All **19 paired and 12 single-side** N and z annotations agree at displayed precision. The z notation, -0.03 control, empirical groups, scan/spin label, 100 dE axis and 5,484/5,587 denominator are present. That fraction concerns the comparison population. The plotted zero-flag W3 subsample has 1,075 objects. No remaining R1 layout defect here. Change the inner and outer belt labels to heliocentric distance bins since the cuts use mean r.

## 7. Scale v1.0 ruling and disposition

**Primary S · E2 · [INFRA].** A shared reference catalog can yield a radically different physical inference under plausible changes in date association. The dated witnesses, the test on actual V2 parameters and the object-excluded comparison justify changing how users handle ambiguous paired fits. That is the level of practical consequence illustrated by [anchor #1450](https://github.com/macrogrants/skydex/pull/1450). The endorsed intervention is verification or quarantine. A validated correction is absent. A fit-member audit establishing correct date attachment and reproducing the apparent reversals by filtering alone would overturn the misassociation interpretation. The precise affected list and causal mechanism have at most E1 support.

**Secondary A · E2 · [PHYS].** The magnitude, sign, color and matched wavelength dependence survive credible controls. Thermal storage is a persuasive explanation. The distinction between a demonstrated variation and its physical cause matters as in [anchor #1472](https://github.com/macrogrants/skydex/pull/1472). A calibrated analysis removing the spin interaction or finding an equal matched reflected-light response would challenge the lag interpretation. The evidence supports a population measurement. It does not supply a reusable inertia calibration.

I grade the weakest indispensable part of each proposition. The archive result has portfolio precedence. The grades do not add. The INFRA ceiling is S · E3. These are retrospective tests. Multiple distribution paths, fresh calculations and repeated use of the same spacecraft exposures do not establish another team's replication. **Box 16 remains external pending.** Independent validation of the specific archive defect or an accepted correction, and independent recovery of the paired photometric observable and controls, are the respective routes toward E3.

### Required for a fresh certification decision

1. **Fix custody checks.** Validate canonical signed integer IDs and enforce numeric uniqueness. Compare all retained numerical headlines against regenerated results and make the pin part of the documented certification command. Preserve both R1 regression tests and add the R2 counterexamples. Keep local resealing separate from trusted verification.
2. **Remove unsupported truth labels.** Use count-agreement controls consistently in code, output and prose. Supply actual fit-member evidence for any confirmed assignment. Preserve all conditional denominators, distinguish the two archive distributions and keep the quarantine recommendation.
3. **Correct the science narrative.** Separate the 1,613 numbered pairs, 814 pairs remaining after exclusion, 154 matched four-band pairs and their intersection. Narrow the trend and purity language, complete the comparator and vector recipes, correct the null means, Wilson rounding and version details, and qualify the solver norm and grid comparison. Keep the physical-parameter withdrawals.
4. **Align figures and release records.** Resolve the remaining annotation and guide crossings or state the narrower graphical criterion actually tested. Retain the verified clipping and text checks. Issue a new immutable candidate with a new external pin and repeat both cold runs and independent mutations. Preserve the current bytes as evidence.

The two measurements merit preservation. The surviving consistency failures and unsupported labels prevent certification of this release. Neither finding is killed.

VERDICT: ASTRA_NEEDS_FIX
