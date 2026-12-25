# Gate V0 Prior-Art & Novelty Audit - Front 86 (`bundle_p2_v5`)

**Date (UTC):** 2026-12-25  
**Front:** 86 (`NEOWISE V2.0` Epoch-Association Forensics + `WISE All-Sky x Gaia DR4` Within-Object Asteroid Diurnal Thermal Contrast)  
**Gate V0 Decision:** **BRANCH 2 - PROCEED WITH EXPLICIT PRIOR-ART CREDIT**  
**Frozen Receipt File:** `data/gate_v0_receipts.json` (all arXiv/OpenAlex/Crossref/Zenodo/SkyDex queries HTTP 200; R1 HTTP 429 arXiv query retried cleanly on 2026-12-25 UTC)

---

## 1. Live Multi-Index Prior-Art Sweep

1. **arXiv API (`export.arxiv.org`, all queries HTTP 200 after retry):**
   - Gaia DR4 + asteroid / Solar System / SSO: primary spin-inversion release is **Cellino et al. (2026)** (`arXiv:2612.05482v2`, v2 dated `2026-12-04`; v1 `2026-12-03`), supplying spin solutions and pole-sign conventions; 0 mentions of WISE/NEOWISE thermal lag or archive epoch inconsistencies.
   - WISE / NEOWISE pre- vs post-opposition thermal asymmetry: **MacLennan & Emery (2019)** (`arXiv:1811.02849`) established the physical principle of pre-/post-opposition thermal asymmetry and the use of WISE thermal data to probe diurnal thermal inertia; `MacLennan & Emery (2021)` (`arXiv:2103.08371`) and `Hung et al. (2022)` modeled individual/medium-N samples. **No claim is made here to the first detection of asteroid thermal lag in general.**
   - Retried `all:NEOWISE AND all:asteroid AND all:"thermal inertia" AND all:spin` (HTTP 200, 1 hit: `arXiv:2103.13721v1`, lunar thermal-IR benchmark).
2. **Zenodo (`zenodo.org/api/records`) & OpenAlex / Crossref:**
   - **CRITICAL PRIOR ART CREDITED:** **Ilpo Vaatainen (2026)**, Zenodo Concept DOI `10.5281/zenodo.23656991` (v1 `2026-10-26`: `10.5281/zenodo.23656992`; v3 `2026-11-24`: `10.5281/zenodo.24495908`, companion archive to *Icarus* manuscript `ICARUS-D-26-00687`, **in revision**).
   - **J. Durech & J. Hanus (2026)** (`10.5281/zenodo.22812438`, `arXiv:2610.06082`, optical asteroid spin models; `21,758` parsed distinct numbered primary records + `13,583` continuations vs `21,763` stated in Zenodo deposit description; `9,436` partial solutions -> `29,856` robust signs).
   - **S. H. Chawla (2026)** (`10.5281/zenodo.25573171`, `arXiv:2612.40184`, Gaia DR4 period reliability score `p_correct`).
   - Zero prior Zenodo records report the `NEOWISE V2.0` (`neowisesbpropv2` / `neowise_mainbelt.csv`) paired epoch-association reversal or this paired 4-band WISE All-Sky x Gaia DR4 experiment.
3. **SkyDex (`github.com/macrogrants/skydex`):**
   - Full repository tree + open PRs audited: 0 overlap with WISE/NEOWISE thermal lag or `NEOWISE V2.0` epoch-association inconsistencies. Related Gaia DR4 asteroid work (`findings/gaia-dr4-kirkwood-yarkovsky-spin-shadows.md`) examines Kirkwood gap spin distributions using Gaia DR4 spins alone.

---

## 2. Explicit Credit & Exact Novelty Boundary

**Explicit Prior-Art Credits:**
- **MacLennan & Emery (2019)** (`arXiv:1811.02849`): physical principle of pre-/post-opposition asteroid thermal asymmetry and WISE thermal-inertia probing.
- **Ilpo Vaatainen (2026)** (`10.5281/zenodo.23656991` / `24495908`, `ICARUS-D-26-00687`): priority on the population-scale `N ~ 14,580` NEOWISE V2.0 morning-vs-afternoon beaming-parameter test (`delta_eta = -0.0301 +/- 0.0031, z = -9.73` using D&H spins) and discovery of the anomalously weak same-object two-epoch paired result (`N = 1,435, z = -1.432`, side term `+0.0464, z = +12.35`). **Accurate status framing:** `ICARUS-D-26-00687` is **in revision**; in v3 the author retained the preregistered statistic, qualified its interpretation after systematics checks, and withdrew the earlier thermal-inertia inference. Neither the manuscript nor the exploratory paired test is withdrawn.

**Narrowed Dual Novelty Beyond Prior Art (`Branch 2`):**
1. **Archive-Integrity Finding (`S · E2 · [INFRA]`):** Demonstrates an upstream epoch-to-fit association inconsistency in paired cryogenic main-belt fits distributed in NASA/IPAC IRSA `NEOWISE V2.0` (`neowisesbpropv2`, independently tested distribution; direct SBN PDS4 `neowise_mainbelt.csv` download returned HTTP 403 challenge and was not bypassed): conditional count discordance `124/330 = 37.58%` (Wilson `32.52-42.92%`), independent out-of-sample non-Vaatainen IRSA V2.0 discordance `292/652 = 44.79%` W3 / `303/660 = 45.91%` W4 with `443/486 = 91.15%` count-vs-model agreement and opposite mean residual behavior in count-agreement controls (`22/261` still favor reversal photometrically), four dated MPC `C51` / IRSA V2.0 / VizieR / All-Sky witnesses, and diagnostic reassignment on actual IRSA V2.0 parameters shifting the original `1,435`-object `eta` test from `z = -1.432` to `z = -7.930` (`980` separated pairs: `-1.523 -> -10.190`). Recommends quarantining ambiguous paired dates or verifying against single exposures rather than bulk automated swapping.
2. **Physical Measurement (`A · E2 · [PHYS]`):** Joins pre-aggregated raw WISE All-Sky 4-band cryogenic photometry (`W1-W4`) with Gaia DR4 `SsoSource` signed spins across `N = 1,613` primary numbered asteroids (`1,604` JPL `MBA/IMB/OMB` + `9` other orbital classes; `814` disjoint from the swap audit; `154` common 4-band; `44` intersection) and `N = 14,448` disjoint single-side bodies, delivering a multiband opposite-side contrast (`W3 -0.0972 mag, z = -27.12`; `W4 -0.0741 mag, z = -23.30`; `100 dln S +0.950%, z = +10.09`; `100 dE +0.916%, z = +10.15`) with matched W1 reflected-light control (`z = +0.07`; common 4-band `N = 154` W1 `z = -0.36`), low-projection control (`0-20 deg`, `z = -0.03`), slow-rotator endpoint, time-stratified `192`-stratum shuffles, alternate-pole check, and Chawla+26 period-reliability check.
