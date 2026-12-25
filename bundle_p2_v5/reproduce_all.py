#!/usr/bin/env python3
"""
Offline P2 v5 Reproducible Pipeline for Front 86:
  1. Archive-Integrity Forensics (S . E2 . [INFRA]):
     Separates (a) conditional NEOWISE V2.0 vs WISE All-Sky frame-count discordance
     with exact Wilson 95% intervals, (b) forward NEATM model diagnostics on BOTH the
     Masiero+2011 VizieR reconstruction and actual NASA/IPAC IRSA neowisesbpropv2 V2.0
     parameters (1,435 strict Vaatainen pairs, 980 V2 model-separated pairs, and 3,641
     independent out-of-sample non-Vaatainen IRSA V2.0 pairs), (c) a distinct new raw
     WISE All-Sky W3/W4/S measurement on Vaatainen's N=1,328 D&H subset, and
     (d) explicit quarantine guidance against bulk automated epoch swapping.
  2. Within-Object Multi-Band Thermal Lag & Controls (A . E2 . [PHYS]):
     Joins pre-aggregated raw WISE All-Sky 4-band cryogenic photometry with Gaia DR4
     SsoSource signed spins across N=1,613 numbered opposite-side pairs (1,604 JPL
     MBA/IMB/OMB + 9 other orbital classes; 814 disjoint from the swap audit) and
     N=14,448 single-side bodies, with matched W1 reflected-light control,
     low-projection (0-20 deg) and slow-rotator (>300 h) controls, exact 10,000
     global and 192-stratum time-stratified permutations, alternate-pole and Chawla+26
     period-reliability checks, and honest rejection of an exact sin|beta| flux law.
  3. Illustrative Smooth-Sphere Thermophysics & Yarkovsky Diagnostics (NOT E2 target):
     Exact periodic semi-infinite Fourier smooth-sphere solver (u^4 + Theta_ss F^-1[sqrt(ik)F(u)]
     = insolation, global residual < 1e-12 across all rings including exact u=0 dark rings,
     120x24 vs 240x48 observable stability check), within-bin 2x2 W3/W4 HC1 influence
     covariance propagation, and direct Theta_ss maximum absolute diurnal Yarkovsky projection
     (PSJ/ad0226 Eqs. 1-5).

Runs 100% offline under bare Python 3.12 (`python -B -W error::RuntimeWarning`) with ONLY
stdlib + numpy + matplotlib (zero network imports, zero pandas/duckdb/scipy, zero
warnings.filterwarnings, zero U+2013/U+2014 Unicode dashes). Enforces raw csv.reader schema
validation (non-empty unique trimmed headers, required columns, strict constant row width)
AND canonical signed-integer + 64-bit 1-to-1 Gaia source_id bijection validation within and
across input tables before any science computation, and exits nonzero if dynamic acceptance
criteria fail.
"""
import argparse
import csv
import json
import math
import os
import re
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np

# Empirical Gaia DR4 taxonomic_class integer groupings calibrated vs NEOWISE geometric albedo pV
# (high-pV stony S-like ~0.26; low-pV dark C-like ~0.07; intermediate-pV X-like ~0.15; null encoded as -1)
S_CODES = frozenset({3, 11, 13, 4, 26, 19, 33, 17, 27, 12, 32})
C_CODES = frozenset({28, 9, 29, 5, 10, 1, 23})
X_CODES = frozenset({15, 25, 30})

# Physical constants (SI, CODATA 2018)
H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23
SIGMA_SB = 5.670374419e-8
AU_M = 1.495978707e11
YR_S = 365.25 * 86400.0
GM_SUN = 1.3271244e20
S0_SOLAR = 1361.0
EPS_EMISS = 0.90
L3_UM = 11.5608
L4_UM = 22.0883
F0_W3 = 31.674
F0_W4 = 8.363
HC_KB_UM = 14387.77

# Wright et al. (2010) Table 1 WISE W3/W4 blackbody color corrections (with low-T extension)
TG_WRIGHT = np.array([100.0, 141.0, 200.0, 283.0, 400.0, 566.0, 800.0])
FC3_WRIGHT = np.array([2.6588, 1.4002, 1.0006, 0.8791, 0.8622, 0.8833, 0.9125])
FC4_WRIGHT = np.array([1.0032, 0.9852, 0.9833, 0.9865, 0.9903, 0.9935, 0.9958])

TG_EXT = np.array([60.0, 100.0, 141.0, 200.0, 283.0, 400.0, 566.0, 800.0])
FC3_EXT = np.array([12.0, 2.6588, 1.4002, 1.0006, 0.8791, 0.8622, 0.8833, 0.9125])
FC4_EXT = np.array([1.03, 1.0032, 0.9852, 0.9833, 0.9865, 0.9903, 0.9935, 0.9958])

T_GRID = np.exp(np.linspace(np.log(90.0), np.log(800.0), 4000))


def _planck_um(lam_um, T):
    x = np.minimum(HC_KB_UM / (lam_um * np.maximum(T, 10.0)), 700.0)
    return (1.0 / (lam_um ** 3)) / np.expm1(x)


def _fc3_of_T(T):
    return np.exp(np.interp(np.log(np.clip(T, 60.0, 800.0)), np.log(TG_EXT), np.log(FC3_EXT)))


def _fc4_of_T(T):
    return np.interp(np.clip(T, 60.0, 800.0), TG_EXT, FC4_EXT)


_C3_G = np.exp(np.interp(np.log(T_GRID), np.log(TG_WRIGHT), np.log(FC3_WRIGHT)))
_C4_G = np.interp(np.log(T_GRID), np.log(TG_WRIGHT), FC4_WRIGHT)
_COL_GRID = -2.5 * np.log10((_planck_um(L3_UM, T_GRID) * _C3_G / F0_W3) / (_planck_um(L4_UM, T_GRID) * _C4_G / F0_W4))


def color_temp_from_w34(w3_minus_w4_cal):
    return np.interp(-w3_minus_w4_cal, -_COL_GRID, T_GRID)


def wilson_ci(k, n, z=1.959963984540054):
    """Exact Wilson score confidence interval for binomial proportion k/n."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / float(n)
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def hc1_ols(X, y):
    """Ordinary least squares with HC1 heteroskedasticity-robust standard errors via QR."""
    n, k = X.shape
    if n <= k + 1:
        return np.full(k, np.nan), np.full(k, np.nan)
    Q, R = np.linalg.qr(X, mode="reduced")
    b = np.linalg.solve(R, Q.T @ y)
    res = y - X @ b
    R_inv = np.linalg.inv(R)
    XtX = R_inv @ R_inv.T
    XR = X * res[:, None]
    cov = (n / float(n - k)) * (XtX @ (XR.T @ XR) @ XtX)
    se = np.sqrt(np.maximum(np.diag(cov), 1e-30))
    return b, se


def hc1_cov_2d_intercept(X, y1, y2):
    """Within-bin 2x2 HC1 covariance matrix for the intercept coefficient across two outcomes on identical objects."""
    n, k = X.shape
    Q, R = np.linalg.qr(X, mode="reduced")
    b1 = np.linalg.solve(R, Q.T @ y1)
    b2 = np.linalg.solve(R, Q.T @ y2)
    r1 = y1 - X @ b1
    r2 = y2 - X @ b2
    R_inv = np.linalg.inv(R)
    XtX = R_inv @ R_inv.T
    w0 = XtX[0, :] @ X.T
    psi1 = w0 * r1
    psi2 = w0 * r2
    sc = n / float(n - k)
    v11 = sc * float(np.dot(psi1, psi1))
    v22 = sc * float(np.dot(psi2, psi2))
    v12 = sc * float(np.dot(psi1, psi2))
    corr = v12 / math.sqrt(max(v11 * v22, 1e-30))
    return np.array([[v11, v12], [v12, v22]], dtype=np.float64), float(corr)


def _fval(s):
    if s is None or s == "":
        return float("nan")
    return float(s)


INPUT_CSV_REQUIRED_COLS = {
    "wise_gaia_epoch_aggregates.csv": [
        "number_mp", "source_id", "side", "n_frames", "n_w1", "n_w2",
        "mjd_mean", "mjd_min", "mjd_max", "w1_mean", "w2_mean", "w3_mean", "w4_mean",
        "e3_mean", "e4_mean", "S_mean", "E_mean", "rhelio_mean", "rtopo_mean",
        "phase_mean", "amag_mean", "ecc_mean", "mconf_mean", "gal_b_mean", "hlon_deg",
        "sx", "sy", "sz", "ox", "oy", "oz",
        "spin_period", "pole_long", "pole_lat", "pole_long2", "pole_lat2",
        "phot_inversion_flags", "taxonomic_class",
    ],
    "gaia_dh_spin_agreement.csv": [
        "number_mp", "source_id", "gaia_spin_period", "gaia_pole_lat",
        "gaia_flags", "dh_prog", "dh_w",
    ],
    "neowise_v2_irsa_strict_1435.csv": [
        "number_mp", "dh_prog", "nw_S_E", "nw_S_L", "row1_is_early",
        "v2_jd_E", "v2_jd_L", "v2_n1_E", "v2_n3_E", "v2_n4_E",
        "v2_n1_L", "v2_n3_L", "v2_n4_L",
        "v2_D_E", "v2_pV_E", "v2_eta_E", "v2_ref_E", "v2_fit_E",
        "v2_D_L", "v2_pV_L", "v2_eta_L", "v2_ref_L", "v2_fit_L",
        "as_nqual_E", "as_nqual_L", "as_ncl_E", "as_ncl_L", "as_side_E", "as_side_L",
        "as_w3_E", "as_w4_E", "as_w3_L", "as_w4_L",
        "as_r_E", "as_d_E", "as_a_E", "as_r_L", "as_d_L", "as_a_L",
        "as_S_E", "as_S_L", "mas_matched", "mas_rec_e_first",
        "mas_D_E", "mas_pV_E", "mas_eta_E", "mas_D_L", "mas_pV_L", "mas_eta_L",
        "mas_n1_E", "mas_n1_L",
    ],
    "neowise_v2_swap_audit.csv": [
        "number_mp", "dh_prog", "nw_nw3_E", "nw_nw3_L",
        "as_nraw_E", "as_nraw_L", "as_ncl_E", "as_ncl_L",
        "as_w3_E", "as_w4_E", "as_w3_L", "as_w4_L",
        "as_r_E", "as_d_E", "as_a_E", "as_r_L", "as_d_L", "as_a_L",
        "mas_matched", "mas_rec_e_first",
        "mas_D_E", "mas_pV_E", "mas_eta_E", "mas_D_L", "mas_pV_L", "mas_eta_L",
        "mas_n1_E", "mas_n1_L",
    ],
    "neowise_v2_irsa_oos_pairs.csv": [
        "number_mp", "v2_n3_E", "v2_n4_E", "v2_n3_L", "v2_n4_L",
        "v2_D_E", "v2_pV_E", "v2_eta_E", "v2_D_L", "v2_pV_L", "v2_eta_L",
        "as_nqual_E", "as_nqual_L", "as_ncl_E", "as_ncl_L",
        "as_w3_E", "as_w4_E", "as_w3_L", "as_w4_L",
        "as_r_E", "as_d_E", "as_a_E", "as_r_L", "as_d_L", "as_a_L",
    ],
    "chawla26_period_reliability.csv": ["number_mp", "p_correct"],
    "dh_direct_slow_pair_check.csv": [
        "number_mp", "gaia_spin_period", "dh_prog", "dh_period_h",
        "sign_agree", "period_agree_1pct",
    ],
    "wise_allsky_s_medians.csv": ["bin_key", "log_r_bin", "phase_bin", "n_frames", "median_S"],
}


def validate_csv_schema(path, required_cols=None, min_rows=1):
    """
    Validate CSV header uniqueness, non-blank trimmed column names, required columns,
    and strict constant row width using raw csv.reader BEFORE any csv.DictReader call.
    """
    bname = os.path.basename(path)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            raise AssertionError(f"CSV schema error in {bname}: empty file (missing header row)")
        if not header:
            raise AssertionError(f"CSV schema error in {bname}: empty header row")
        seen = set()
        dups = []
        for idx, col in enumerate(header):
            if col == "" or col.strip() == "":
                raise AssertionError(f"CSV schema error in {bname}: blank column name at index {idx}")
            if col != col.strip():
                raise AssertionError(f"CSV schema error in {bname}: untrimmed column name {col!r} at index {idx}")
            if col in seen:
                dups.append(col)
            seen.add(col)
        if dups:
            raise AssertionError(f"CSV schema error in {bname}: duplicate column name(s) {sorted(set(dups))} in header")
        if required_cols is not None:
            missing = [c for c in required_cols if c not in seen]
            if missing:
                raise AssertionError(f"CSV schema error in {bname}: missing required column(s) {missing}")
        expected_width = len(header)
        n_rows = 0
        for lineno, row in enumerate(reader, start=2):
            if len(row) != expected_width:
                raise AssertionError(
                    f"CSV schema error in {bname} row {lineno}: width {len(row)} != header width {expected_width}"
                )
            n_rows += 1
        if n_rows < min_rows:
            raise AssertionError(f"CSV schema error in {bname}: expected >= {min_rows} data rows, got {n_rows}")
    return header, n_rows


def validate_all_input_csv_schemas(data_dir):
    """Validate every CSV in data_dir (including both Gaia-bearing tables) before any DictReader or science replay."""
    checked = set()
    for fn, req in sorted(INPUT_CSV_REQUIRED_COLS.items()):
        full = os.path.join(data_dir, fn)
        if not os.path.exists(full):
            raise FileNotFoundError(f"Missing required input CSV: {full}")
        validate_csv_schema(full, required_cols=req, min_rows=1)
        checked.add(os.path.normpath(full))
    for fn in sorted(os.listdir(data_dir)):
        if fn.lower().endswith(".csv"):
            full = os.path.normpath(os.path.join(data_dir, fn))
            if full not in checked:
                validate_csv_schema(full, required_cols=None, min_rows=1)
                checked.add(full)
    return len(checked)


CANONICAL_SIGNED_INT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
CANONICAL_POS_INT_RE = re.compile(r"^[1-9][0-9]*$")


def _validate_canonical_pos_int(raw_val, field_name):
    if not CANONICAL_POS_INT_RE.fullmatch(raw_val):
        raise AssertionError(f"Non-canonical positive integer for {field_name}: {raw_val!r}")
    return int(raw_val)


def _validate_signed_64bit_sid(raw_sid):
    """Enforce canonical signed decimal representation AND 64-bit negative integer range; return int."""
    if not CANONICAL_SIGNED_INT_RE.fullmatch(raw_sid):
        raise AssertionError(f"Non-canonical signed decimal Gaia SSO source_id: {raw_sid!r}")
    val = int(raw_sid)
    if str(val) != raw_sid or not (-(1 << 63) <= val < 0) or len(raw_sid) < 10:
        raise AssertionError(f"Out-of-range signed 64-bit Gaia SSO source_id: {raw_sid!r}")
    return val


def validate_input_bijections(data_dir):
    """Enforce raw CSV schema checks, canonical signed decimal strings, and strict 1-to-1 integer Gaia source_id bijection across all input tables."""
    validate_all_input_csv_schemas(data_dir)

    num_to_sid = {}
    sid_to_num = {}
    seen_num_side = set()
    n_rows = 0

    with open(os.path.join(data_dir, "wise_gaia_epoch_aggregates.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_rows += 1
            num = _validate_canonical_pos_int(r["number_mp"], "number_mp")
            raw_side = r["side"]
            if not CANONICAL_SIGNED_INT_RE.fullmatch(raw_side):
                raise AssertionError(f"Non-canonical scan side {raw_side!r} for number_mp={num}")
            side = int(raw_side)
            if side not in (-1, 1):
                raise AssertionError(f"Invalid scan side {side} for number_mp={num}")
            if (num, side) in seen_num_side:
                raise AssertionError(f"Duplicate (number_mp, side) key: ({num}, {side})")
            seen_num_side.add((num, side))

            sid_int = _validate_signed_64bit_sid(r["source_id"])
            if num in num_to_sid and num_to_sid[num] != sid_int:
                raise AssertionError(f"Inconsistent Gaia source_id across sides for number_mp={num}: {num_to_sid[num]} vs {sid_int}")
            if sid_int in sid_to_num and sid_to_num[sid_int] != num:
                raise AssertionError(f"Reused numeric Gaia source_id {sid_int} across distinct asteroids: {sid_to_num[sid_int]} vs {num}")
            num_to_sid[num] = sid_int
            sid_to_num[sid_int] = num

    # Cross-check gaia_dh_spin_agreement.csv integer bijection and cross-file agreement
    dh_num_to_sid = {}
    dh_sid_to_num = {}
    with open(os.path.join(data_dir, "gaia_dh_spin_agreement.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            num = _validate_canonical_pos_int(r["number_mp"], "number_mp")
            sid_int = _validate_signed_64bit_sid(r["source_id"])
            if num in dh_num_to_sid:
                raise AssertionError(f"Duplicate number_mp {num} in gaia_dh_spin_agreement.csv")
            if sid_int in dh_sid_to_num:
                raise AssertionError(f"Duplicate numeric source_id {sid_int} in gaia_dh_spin_agreement.csv")
            if num in num_to_sid and num_to_sid[num] != sid_int:
                raise AssertionError(f"Cross-table source_id mismatch for number_mp={num}: {num_to_sid[num]} vs {sid_int}")
            if sid_int in sid_to_num and sid_to_num[sid_int] != num:
                raise AssertionError(f"Cross-table numeric source_id reuse {sid_int}: {sid_to_num[sid_int]} vs {num}")
            dh_num_to_sid[num] = sid_int
            dh_sid_to_num[sid_int] = num

    # Enforce unique canonical number_mp in IRSA V2 and auxiliary tables
    for fn, expected_min in [
        ("neowise_v2_irsa_strict_1435.csv", 1435),
        ("neowise_v2_irsa_oos_pairs.csv", 3641),
        ("chawla26_period_reliability.csv", 29000),
        ("dh_direct_slow_pair_check.csv", 84),
    ]:
        seen = set()
        with open(os.path.join(data_dir, fn), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                num = _validate_canonical_pos_int(r["number_mp"], f"{fn}:number_mp")
                if num in seen:
                    raise AssertionError(f"Duplicate number_mp {num} in {fn}")
                seen.add(num)
        if len(seen) < expected_min:
            raise AssertionError(f"Unexpected row count in {fn}: {len(seen)} < {expected_min}")

    return n_rows, len(num_to_sid)


def load_epoch_aggregates(data_dir):
    rows = []
    p = os.path.join(data_dir, "wise_gaia_epoch_aggregates.csv")
    validate_csv_schema(p, required_cols=INPUT_CSV_REQUIRED_COLS["wise_gaia_epoch_aggregates.csv"], min_rows=1)
    with open(p, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "num": int(r["number_mp"]),
                "source_id": str(r["source_id"]).strip(),
                "side": int(r["side"]),
                "n_frames": int(r["n_frames"]),
                "n_w1": int(r["n_w1"]),
                "n_w2": int(r["n_w2"]),
                "mjd": float(r["mjd_mean"]),
                "mjd_min": float(r["mjd_min"]),
                "mjd_max": float(r["mjd_max"]),
                "w1": _fval(r["w1_mean"]),
                "w2": _fval(r["w2_mean"]),
                "w3": float(r["w3_mean"]),
                "w4": float(r["w4_mean"]),
                "e3": float(r["e3_mean"]),
                "e4": float(r["e4_mean"]),
                "S": float(r["S_mean"]),
                "E": float(r["E_mean"]),
                "r": float(r["rhelio_mean"]),
                "d": float(r["rtopo_mean"]),
                "ph": float(r["phase_mean"]),
                "H": _fval(r["amag_mean"]),
                "ecc": _fval(r["ecc_mean"]),
                "mconf": float(r["mconf_mean"]),
                "gal_b": float(r["gal_b_mean"]),
                "hlon": float(r["hlon_deg"]),
                "sx": float(r["sx"]), "sy": float(r["sy"]), "sz": float(r["sz"]),
                "ox": float(r["ox"]), "oy": float(r["oy"]), "oz": float(r["oz"]),
                "P": float(r["spin_period"]),
                "plon": float(r["pole_long"]),
                "plat": float(r["pole_lat"]),
                "plon2": _fval(r["pole_long2"]),
                "plat2": _fval(r["pole_lat2"]),
                "flags": int(r["phot_inversion_flags"]),
                "tax": int(r["taxonomic_class"]),
            })
    return rows


def build_within_object_pairs(rows, w34_off, tamper_flip_spins=False, tamper_shuffle_seed=None, tamper_zero_lag=False):
    by_num = {}
    for r in rows:
        by_num.setdefault(r["num"], {})[r["side"]] = r

    pair_list = []
    for num in sorted(by_num.keys()):
        dmap = by_num[num]
        if 1 in dmap and -1 in dmap:
            p = dmap[1]
            m = dmap[-1]
            if p["n_frames"] >= 4 and m["n_frames"] >= 4:
                pair_list.append((num, p, m))

    P_vals = np.array([x[1]["P"] for x in pair_list], dtype=np.float64)
    if tamper_flip_spins:
        P_vals = -P_vals
    if tamper_shuffle_seed is not None:
        rng_t = np.random.default_rng(int(tamper_shuffle_seed))
        signs = np.sign(P_vals)
        P_vals = np.abs(P_vals) * rng_t.permutation(signs)

    out = []
    for idx, (num, p, m) in enumerate(pair_list):
        P = float(P_vals[idx])
        sgn = 1.0 if P > 0 else -1.0
        lat_rad = math.radians(p["plat"])
        lon_rad = math.radians(p["plon"])
        px = math.cos(lat_rad) * math.cos(lon_rad)
        py = math.cos(lat_rad) * math.sin(lon_rad)
        pz = math.sin(lat_rad)

        asb_obs_p = abs(px * p["ox"] + py * p["oy"] + pz * p["oz"])
        asb_obs_m = abs(px * m["ox"] + py * m["oy"] + pz * m["oz"])
        asb_sun_p = abs(px * p["sx"] + py * p["sy"] + pz * p["sz"])
        asb_sun_m = abs(px * m["sx"] + py * m["sy"] + pz * m["sz"])

        # Alternate pole solution (where Gaia DR4 provides pole_long2, pole_lat2)
        has_alt = math.isfinite(p["plon2"]) and math.isfinite(p["plat2"])
        if has_alt:
            lat2 = math.radians(p["plat2"])
            lon2 = math.radians(p["plon2"])
            px2 = math.cos(lat2) * math.cos(lon2)
            py2 = math.cos(lat2) * math.sin(lon2)
            pz2 = math.sin(lat2)
            dasb_obs_alt = sgn * (abs(px2 * p["ox"] + py2 * p["oy"] + pz2 * p["oz"]) - abs(px2 * m["ox"] + py2 * m["oy"] + pz2 * m["oz"]))
            dasb_sun_alt = sgn * (abs(px2 * p["sx"] + py2 * p["sy"] + pz2 * p["sz"]) - abs(px2 * m["sx"] + py2 * m["sy"] + pz2 * m["sz"]))
        else:
            dasb_obs_alt = sgn * (asb_obs_p - asb_obs_m)
            dasb_sun_alt = sgn * (asb_sun_p - asb_sun_m)

        # True axis is sgn(P) * p_hat(pole_long, pole_lat) per Cellino et al. (2026)
        def _dot_north_sxo(ep):
            cx = ep["sy"] * ep["oz"] - ep["sz"] * ep["oy"]
            cy = ep["sz"] * ep["ox"] - ep["sx"] * ep["oz"]
            cz = ep["sx"] * ep["oy"] - ep["sy"] * ep["ox"]
            cn = math.sqrt(cx * cx + cy * cy + cz * cz)
            if cn < 1e-12:
                return 0.0
            return (px * cx + py * cy + pz * cz) / cn

        dp_sxo = _dot_north_sxo(p)
        dm_sxo = _dot_north_sxo(m)
        w3d_abs = 0.5 * (abs(dp_sxo) + abs(dm_sxo))
        po_abs_mean = 0.5 * (asb_obs_p + asb_obs_m)
        geom_consistent = bool(dp_sxo > 0.0 and dm_sxo < 0.0)

        # Recompute S directly from epoch-mean W3, W4, r_helio (with calibrated offset and zero-offset sensitivity)
        Sp_recomp = float(color_temp_from_w34(p["w3"] - p["w4"] - w34_off)) * math.sqrt(p["r"])
        Sm_recomp = float(color_temp_from_w34(m["w3"] - m["w4"] - w34_off)) * math.sqrt(m["r"])
        dlnS_recomp = sgn * math.log(Sp_recomp / Sm_recomp)
        Sp_off0 = float(color_temp_from_w34(p["w3"] - p["w4"])) * math.sqrt(p["r"])
        Sm_off0 = float(color_temp_from_w34(m["w3"] - m["w4"])) * math.sqrt(m["r"])
        dlnS_off0 = sgn * math.log(Sp_off0 / Sm_off0)

        dlnS_frame = sgn * math.log(p["S"] / m["S"])
        dE = sgn * (p["E"] - m["E"])

        w3r_p = p["w3"] - 5.0 * math.log10(p["d"])
        w3r_m = m["w3"] - 5.0 * math.log10(m["d"])
        w4r_p = p["w4"] - 5.0 * math.log10(p["d"])
        w4r_m = m["w4"] - 5.0 * math.log10(m["d"])
        dw3 = sgn * (w3r_p - w3r_m)
        dw4 = sgn * (w4r_p - w4r_m)
        dw34 = sgn * ((p["w3"] - p["w4"]) - (m["w3"] - m["w4"]))

        ok_w1 = (p["n_w1"] >= 3 and m["n_w1"] >= 3 and math.isfinite(p["w1"]) and math.isfinite(m["w1"]) and p["w1"] > 8.0 and m["w1"] > 8.0)
        ok_w2 = (p["n_w2"] >= 3 and m["n_w2"] >= 3 and math.isfinite(p["w2"]) and math.isfinite(m["w2"]) and p["w2"] > 7.0 and m["w2"] > 7.0)
        dw1 = sgn * ((p["w1"] - 5.0 * math.log10(p["d"])) - (m["w1"] - 5.0 * math.log10(m["d"]))) if ok_w1 else float("nan")
        dw2 = sgn * ((p["w2"] - 5.0 * math.log10(p["d"])) - (m["w2"] - 5.0 * math.log10(m["d"]))) if ok_w2 else float("nan")

        if tamper_zero_lag:
            rng_z = np.random.default_rng(20260000 + num)
            dw3 = float(rng_z.normal(0.0, 0.14))
            dw4 = float(rng_z.normal(0.0, 0.12))
            dw34 = dw3 - dw4
            dlnS_frame = float(rng_z.normal(0.0, 0.035))
            dlnS_recomp = dlnS_frame
            dlnS_off0 = dlnS_frame
            dE = float(rng_z.normal(0.0, 0.035))

        out.append({
            "num": num, "sgn": sgn, "P": P, "absP": abs(P),
            "plat": p["plat"], "flags": p["flags"], "tax": p["tax"],
            "has_alt_pole": has_alt, "geom_consistent": geom_consistent,
            "mjd_p": p["mjd"], "mjd_m": m["mjd"],
            "span_max_d": max(p["mjd_max"] - p["mjd_min"], m["mjd_max"] - m["mjd_min"]),
            "w3_min": min(p["w3"], m["w3"]), "w4_min": min(p["w4"], m["w4"]),
            "n_min": min(p["n_frames"], m["n_frames"]),
            "e3_max": max(p["e3"], m["e3"]), "e4_max": max(p["e4"], m["e4"]),
            "mconf_max": max(p["mconf"], m["mconf"]),
            "gal_b_min": min(abs(p["gal_b"]), abs(m["gal_b"])),
            "r_mean": 0.5 * (p["r"] + m["r"]), "ph_mean": 0.5 * (p["ph"] + m["ph"]),
            "H_mean": 0.5 * (p["H"] + m["H"]), "ecc_mean": 0.5 * (p["ecc"] + m["ecc"]),
            "w3d_abs": w3d_abs, "po_abs_mean": po_abs_mean,
            "dlnr": sgn * math.log(p["r"] / m["r"]),
            "dph": sgn * (p["ph"] - m["ph"]),
            "dasb_obs": sgn * (asb_obs_p - asb_obs_m),
            "dasb_sun": sgn * (asb_sun_p - asb_sun_m),
            "dasb_obs_alt": dasb_obs_alt,
            "dasb_sun_alt": dasb_sun_alt,
            "dw1": dw1, "dw2": dw2, "dw3": dw3, "dw4": dw4, "dw34": dw34,
            "dlnS": dlnS_frame, "dlnS_recomp": dlnS_recomp, "dlnS_off0": dlnS_off0, "dE": dE,
            "ok_w1": ok_w1, "ok_w2": ok_w2,
        })
    return out


def pair_ols_stats(sub, y_key, include_aspect=True, use_alt_pole=False):
    n = len(sub)
    if n < 12:
        return {"n": n, "est": None, "se": None, "z": None}
    sgn = np.array([x["sgn"] for x in sub], dtype=np.float64)
    dlnr = np.array([x["dlnr"] for x in sub], dtype=np.float64)
    dph = np.array([x["dph"] for x in sub], dtype=np.float64)
    y = np.array([x[y_key] for x in sub], dtype=np.float64)
    if include_aspect:
        ko = "dasb_obs_alt" if use_alt_pole else "dasb_obs"
        ks = "dasb_sun_alt" if use_alt_pole else "dasb_sun"
        do = np.array([x[ko] for x in sub], dtype=np.float64)
        ds = np.array([x[ks] for x in sub], dtype=np.float64)
        X = np.column_stack([np.ones(n), sgn, dlnr, dph, do, ds])
    else:
        X = np.column_stack([np.ones(n), sgn, dlnr, dph])
    b, se = hc1_ols(X, y)
    return {
        "n": int(n),
        "n_prog": int(np.sum(sgn > 0)),
        "n_retr": int(np.sum(sgn < 0)),
        "est": round(float(b[0]), 6),
        "se": round(float(se[0]), 6),
        "z": round(float(b[0] / se[0]), 3),
        "side_offset": round(float(b[1]), 6),
        "side_offset_z": round(float(b[1] / se[1]), 3),
    }


def pair_ols_spin_interacted(sub, y_key):
    """Sensitivity regression allowing all four nuisance slopes to interact with spin sign."""
    n = len(sub)
    sgn = np.array([x["sgn"] for x in sub], dtype=np.float64)
    dlnr = np.array([x["dlnr"] for x in sub], dtype=np.float64)
    dph = np.array([x["dph"] for x in sub], dtype=np.float64)
    do = np.array([x["dasb_obs"] for x in sub], dtype=np.float64)
    ds = np.array([x["dasb_sun"] for x in sub], dtype=np.float64)
    y = np.array([x[y_key] for x in sub], dtype=np.float64)
    X = np.column_stack([np.ones(n), sgn, dlnr, dph, do, ds, sgn * dlnr, sgn * dph, sgn * do, sgn * ds])
    b, se = hc1_ols(X, y)
    return {
        "n": int(n),
        "est": round(float(b[0]), 6), "se": round(float(se[0]), 6), "z": round(float(b[0] / se[0]), 3),
        "side_offset": round(float(b[1]), 6), "side_offset_se": round(float(se[1]), 6),
        "side_offset_z": round(float(b[1] / se[1]), 3),
    }


def pair_prog_retr_split(sub, y_key):
    res = {}
    for lbl, sv in [("prograde", 1.0), ("retrograde", -1.0)]:
        s = [x for x in sub if x["sgn"] == sv]
        n = len(s)
        if n < 10:
            res[lbl] = {"n": n, "est": None, "se": None, "z": None}
            continue
        dlnr = np.array([x["dlnr"] for x in s], dtype=np.float64)
        dph = np.array([x["dph"] for x in s], dtype=np.float64)
        do = np.array([x["dasb_obs"] for x in s], dtype=np.float64)
        ds = np.array([x["dasb_sun"] for x in s], dtype=np.float64)
        y = np.array([x[y_key] for x in s], dtype=np.float64)
        X = np.column_stack([np.ones(n), dlnr, dph, do, ds])
        b, se = hc1_ols(X, y)
        res[lbl] = {"n": int(n), "est": round(float(b[0]), 6), "se": round(float(se[0]), 6), "z": round(float(b[0] / se[0]), 3)}
    return res


def run_pair_permutations(sub, y_key, n_perm=10000, seed=20261225):
    """Exact 10,000 spin-sign permutation null reporting BOTH residualized projection and full partial regression."""
    n = len(sub)
    sgn = np.array([x["sgn"] for x in sub], dtype=np.float64)
    y_raw = np.array([x[y_key] * x["sgn"] for x in sub], dtype=np.float64)
    dlnr_raw = np.array([x["dlnr"] * x["sgn"] for x in sub], dtype=np.float64)
    dph_raw = np.array([x["dph"] * x["sgn"] for x in sub], dtype=np.float64)
    do_raw = np.array([x["dasb_obs"] * x["sgn"] for x in sub], dtype=np.float64)
    ds_raw = np.array([x["dasb_sun"] * x["sgn"] for x in sub], dtype=np.float64)

    Xg = np.column_stack([np.ones(n), dlnr_raw, dph_raw, do_raw, ds_raw])
    Q, _ = np.linalg.qr(Xg, mode="reduced")
    y_res = y_raw - Q @ (Q.T @ y_raw)
    s_res = sgn - Q @ (Q.T @ sgn)

    # Residualized projection statistic: 0.5*(mean(y_res|s>0) - mean(y_res|s<0)) = (s' M y)/(n * var(s))
    obs_proj = float(0.5 * (y_res[sgn > 0].mean() - y_res[sgn < 0].mean()))
    # Exact partial regression coefficient: (s' M y) / (s' M s) == HC1 OLS intercept
    obs_full = float(np.dot(s_res, y_res) / np.dot(s_res, s_res))

    rng = np.random.default_rng(seed)
    nulls_proj = np.empty(n_perm, dtype=np.float64)
    nulls_full = np.empty(n_perm, dtype=np.float64)
    for i in range(n_perm):
        sp = rng.permutation(sgn)
        nulls_proj[i] = 0.5 * (y_res[sp > 0].mean() - y_res[sp < 0].mean())
        sr = sp - Q @ (Q.T @ sp)
        nulls_full[i] = float(np.dot(sr, y_res) / np.dot(sr, sr))

    sd_proj = float(nulls_proj.std(ddof=1))
    exc_proj = int(np.sum(np.abs(nulls_proj) >= abs(obs_proj)))
    sd_full = float(nulls_full.std(ddof=1))
    exc_full = int(np.sum(np.abs(nulls_full) >= abs(obs_full)))
    return {
        "n_perm": int(n_perm),
        "obs_residualized_projection": round(obs_proj, 6),
        "null_mean_projection": round(float(nulls_proj.mean()), 6),
        "null_sd_projection": round(sd_proj, 6),
        "max_abs_null_projection": round(float(np.max(np.abs(nulls_proj))), 6),
        "perm_ratio_projection": round(float(obs_proj / sd_proj), 3) if sd_proj > 0.0 else 0.0,
        "exceed_count": exc_proj,
        "obs_partial_regression": round(obs_full, 6),
        "null_sd_partial_regression": round(sd_full, 6),
        "perm_ratio_partial_regression": round(float(obs_full / sd_full), 3) if sd_full > 0.0 else 0.0,
        "exceed_count_partial_regression": exc_full,
        "p_mc_plus_one_floor": round(float((exc_proj + 1) / float(n_perm + 1)), 6),
    }, nulls_proj


def run_time_stratified_permutations(sub, y_keys=("dw3", "dw4", "dlnS"), n_perm=10000, seed=8617):
    """Restricted permutations within 192 strata (7-d visit1 x 7-d visit2 x 15-deg lat x flags==0/>0)."""
    n = len(sub)
    strata = {}
    for idx, x in enumerate(sub):
        b1 = int((x["mjd_p"] - 55203.0) // 7.0)
        b2 = int((x["mjd_m"] - 55203.0) // 7.0)
        blat = int(x["plat"] // 15.0)
        bflg = 0 if x["flags"] == 0 else 1
        strata.setdefault((b1, b2, blat, bflg), []).append(idx)
    idx_groups = [np.array(strata[k], dtype=np.int64) for k in sorted(strata.keys())]

    sgn = np.array([x["sgn"] for x in sub], dtype=np.float64)
    dlnr_r = np.array([x["dlnr"] * x["sgn"] for x in sub], dtype=np.float64)
    dph_r = np.array([x["dph"] * x["sgn"] for x in sub], dtype=np.float64)
    do_r = np.array([x["dasb_obs"] * x["sgn"] for x in sub], dtype=np.float64)
    ds_r = np.array([x["dasb_sun"] * x["sgn"] for x in sub], dtype=np.float64)
    Xg = np.column_stack([np.ones(n), dlnr_r, dph_r, do_r, ds_r])
    Q, _ = np.linalg.qr(Xg, mode="reduced")
    s_res = sgn - Q @ (Q.T @ sgn)
    s_denom = float(np.dot(s_res, s_res))

    y_res_map = {}
    obs_map = {}
    for yk in y_keys:
        yr = np.array([x[yk] * x["sgn"] for x in sub], dtype=np.float64)
        yres = yr - Q @ (Q.T @ yr)
        y_res_map[yk] = yres
        obs_map[yk] = float(np.dot(s_res, yres) / s_denom)

    rng = np.random.default_rng(seed)
    nulls = {yk: np.empty(n_perm, dtype=np.float64) for yk in y_keys}
    for it in range(n_perm):
        sp = sgn.copy()
        for g in idx_groups:
            if len(g) > 1:
                sp[g] = rng.permutation(sp[g])
        sr = sp - Q @ (Q.T @ sp)
        den = float(np.dot(sr, sr))
        for yk in y_keys:
            nulls[yk][it] = float(np.dot(sr, y_res_map[yk]) / den)

    out = {"n_strata": int(len(idx_groups)), "n_perm": int(n_perm), "seed": int(seed), "outcomes": {}}
    for yk in y_keys:
        arr = nulls[yk]
        obs = obs_map[yk]
        sd = float(arr.std(ddof=1))
        exc = int(np.sum(np.abs(arr) >= abs(obs)))
        out["outcomes"][yk] = {
            "obs_partial_regression": round(obs, 6),
            "restricted_null_mean": round(float(arr.mean()), 6),
            "restricted_null_sd": round(sd, 6),
            "exceed_count": exc,
            "p_mc_plus_one_floor": round(float((exc + 1) / float(n_perm + 1)), 6),
        }
    return out


def solve_periodic_fourier_tpm(Tss_ref=233.0, alpha_deg=20.0, ds_deg=15.0, exact_spherical_phase=True, nlat=48, nlon=240):
    """
    Exact periodic semi-infinite smooth-sphere 1D thermal solver:
      u^4 + Theta_ss * F^-1[ sqrt(i * k) * F(u) ] = insolation
    solved via damped Newton iteration on each illuminated latitude circle.
    Eliminates depth-stencil sqrt(2) normalization and explicit time-centering bias.
    """
    lats = (np.arange(nlat) + 0.5) / nlat * np.pi - np.pi / 2.0
    lons = (np.arange(nlon) + 0.5) / nlon * 2.0 * np.pi - np.pi
    cosl = np.cos(lats)[:, None]
    sinl = np.sin(lats)[:, None]
    nx = cosl * np.cos(lons)[None, :]
    ny = cosl * np.sin(lons)[None, :]
    nzv = np.repeat(sinl, nlon, axis=1)
    da = np.repeat(cosl, nlon, axis=1)

    ds = math.radians(ds_deg)
    if exact_spherical_phase:
        # True angular separation alpha_deg between Sun(lat=ds, lon=0) and Obs(lat=ds, lon=dlon)
        cos_dlon = (math.cos(math.radians(alpha_deg)) - (math.sin(ds) ** 2)) / (math.cos(ds) ** 2)
        dlon = math.acos(min(max(cos_dlon, -1.0), 1.0))
    else:
        dlon = math.radians(alpha_deg)
    ox = math.cos(ds) * math.cos(dlon)
    oy = math.cos(ds) * math.sin(dlon)
    oz = math.sin(ds)
    true_phase_deg = math.degrees(math.acos(min(max(math.cos(ds) * ox + math.sin(ds) * oz, -1.0), 1.0)))

    # Real Fourier conduction operator C_op such that (C_op @ u) = F^-1[sqrt(i*k) * F(u)]
    freqs = np.fft.rfftfreq(nlon, d=1.0 / nlon)
    mult = np.sqrt(1j * freqs)
    if nlon % 2 == 0:
        mult[-1] = math.sqrt(0.5 * freqs[-1])
    C_op = np.fft.irfft(np.fft.rfft(np.eye(nlon), axis=0) * mult[:, None], n=nlon, axis=0)

    thetas = [0.05, 0.10, 0.20, 0.35, 0.55, 0.85, 1.30, 2.00, 3.20, 5.00]
    grid = []
    max_eq_residual = 0.0
    n_dark_ring_evals = 0
    max_dark_u = 0.0
    max_dark_residual = 0.0
    for Th in thetas:
        surf = np.zeros((nlat, nlon), dtype=np.float64)
        A_cond = Th * C_op
        for i in range(nlat):
            ins = np.maximum(0.0, math.cos(lats[i]) * math.cos(ds) * np.cos(lons) + math.sin(lats[i]) * math.sin(ds))
            is_dark = float(np.max(ins)) <= 0.0
            if is_dark:
                u = np.zeros(nlon, dtype=np.float64)
            else:
                u_mean = max(float(np.mean(ins)), 1e-6) ** 0.25
                u = np.maximum(0.5 * u_mean + 0.5 * (ins ** 0.25), 0.05)
                for _ in range(40):
                    F = (u ** 4) + A_cond @ u - ins
                    if float(np.max(np.abs(F))) < 1e-12:
                        break
                    J = np.diag(4.0 * (u ** 3)) + A_cond
                    du = np.linalg.solve(J, -F)
                    step = 1.0
                    while np.any(u + step * du <= 1e-4) and step > 1e-4:
                        step *= 0.5
                    u = u + step * du
            res_i = float(np.max(np.abs((u ** 4) + A_cond @ u - ins)))
            if is_dark:
                n_dark_ring_evals += 1
                du_max = float(np.max(np.abs(u)))
                if du_max > max_dark_u:
                    max_dark_u = du_max
                if res_i > max_dark_residual:
                    max_dark_residual = res_i
            if res_i > max_eq_residual:
                max_eq_residual = res_i
            surf[i, :] = u

        T_map = Tss_ref * surf

        def _disk(sy_sign):
            mu = nx * ox + ny * (sy_sign * oy) + nzv * oz
            m = mu > 0.0
            w = mu[m] * da[m]
            Tm = T_map[m]
            F3 = float(np.sum(_planck_um(L3_UM, Tm) * _fc3_of_T(Tm) * w))
            F4 = float(np.sum(_planck_um(L4_UM, Tm) * _fc4_of_T(Tm) * w))
            return F3, F4

        F3a, F4a = _disk(+1.0)
        F3m, F4m = _disk(-1.0)
        dw3 = -2.5 * math.log10(F3a / F3m)
        dw4 = -2.5 * math.log10(F4a / F4m)
        ca = -2.5 * math.log10((F3a / F0_W3) / (F4a / F0_W4))
        cm = -2.5 * math.log10((F3m / F0_W3) / (F4m / F0_W4))
        dlnT = math.log(float(color_temp_from_w34(ca)) / float(color_temp_from_w34(cm)))
        grid.append({"Theta": Th, "dW3": dw3, "dW4": dw4, "dC": dw3 - dw4, "dlnT": dlnT})
    meta = {
        "nlon": int(nlon), "nlat": int(nlat),
        "dlon_deg": round(math.degrees(dlon), 3),
        "true_phase_deg": round(true_phase_deg, 3),
        "max_equation_residual": float(f"{max_eq_residual:.3e}"),
        "n_dark_ring_evals": int(n_dark_ring_evals),
        "max_dark_ring_u": float(max_dark_u),
        "max_dark_ring_residual": float(max_dark_residual),
        "residual_norm_scope": "global_all_latitude_rings_including_exact_zero_dark_rings",
    }
    return grid, meta


def fit_tpm_diagnostic(period_bins, grid_fine, meta_fine, grid_coarse, meta_coarse, grid_dlon20, Tss_ref=233.0, atten=0.7741):
    """
    Illustrative diagnostic smooth-sphere TPM scaling (NOT part of E2 certification target).
    Propagates within-bin 2x2 W3/W4 HC1 influence covariance, drops double-counted 20-dof
    joint fit, verifies 120x24 vs 240x48 grid convergence, and uses Theta_ss directly in
    Yarkovsky scaling per PSJ/ad0226 Eqs. 1-5.
    """
    gams = np.geomspace(5.0, 220.0, 240)

    def _fit_one(grid, att_val):
        th_a = np.array([g["Theta"] for g in grid])
        w3_a = np.array([g["dW3"] for g in grid])
        w4_a = np.array([g["dW4"] for g in grid])
        lt_a = np.array([g["dlnT"] for g in grid])

        cov_vals = []
        diag_vals = []
        col_vals = []
        for gam in gams:
            c_cov = 0.0
            c_diag = 0.0
            c_col = 0.0
            for b in period_bins:
                Th = gam * math.sqrt(2.0 * math.pi / (b["P_med_h"] * 3600.0)) / (EPS_EMISS * SIGMA_SB * (Tss_ref ** 3))
                pw3 = att_val * float(np.interp(Th, th_a, w3_a))
                pw4 = att_val * float(np.interp(Th, th_a, w4_a))
                plt = att_val * float(np.interp(Th, th_a, lt_a))
                dv = np.array([b["dw3"]["est"] - pw3, b["dw4"]["est"] - pw4], dtype=np.float64)
                c_cov += float(dv @ b["_cov34_inv"] @ dv)
                c_diag += ((b["dw3"]["est"] - pw3) / max(float(b["dw3"]["se"]), 1e-6)) ** 2 + ((b["dw4"]["est"] - pw4) / max(float(b["dw4"]["se"]), 1e-6)) ** 2
                c_col += ((b["dlnS"]["est"] - plt) / max(float(b["dlnS"]["se"]), 1e-6)) ** 2
            cov_vals.append(c_cov)
            diag_vals.append(c_diag)
            col_vals.append(c_col)

        def _best_and_ci(vals):
            arr = np.array(vals)
            ib = int(np.argmin(arr))
            cb = float(arr[ib])
            in_ci = gams[arr <= cb + 1.0]
            return float(gams[ib]), cb, [round(float(in_ci[0]), 2), round(float(in_ci[-1]), 2)]

        g_cov, x_cov, ci_cov = _best_and_ci(cov_vals)
        g_diag, x_diag, ci_diag = _best_and_ci(diag_vals)
        g_col, x_col, ci_col = _best_and_ci(col_vals)
        return {
            "gamma_flux_cov2x2_SI": round(g_cov, 2),
            "gamma_flux_cov2x2_grid_dchi2_le_1": ci_cov,
            "chi2_flux_cov2x2_13dof": round(x_cov, 2),
            "gamma_flux_diag_ref_SI": round(g_diag, 2),
            "gamma_flux_diag_ref_grid_dchi2_le_1": ci_diag,
            "chi2_flux_diag_ref_13dof": round(x_diag, 2),
            "gamma_color_SI": round(g_col, 2),
            "gamma_color_grid_dchi2_le_1": ci_col,
            "chi2_color_6dof": round(x_col, 2),
        }

    fit_fine = _fit_one(grid_fine, atten)
    fit_coarse = _fit_one(grid_coarse, atten)
    fit_dlon20 = _fit_one(grid_dlon20, atten)

    # Attenuation sensitivity check
    atten_sens = {}
    for av in (1.0, 0.8804, atten, 0.70):
        f_av = _fit_one(grid_fine, av)
        atten_sens[f"atten_{av:.4f}"] = {
            "gamma_flux_cov2x2_SI": f_av["gamma_flux_cov2x2_SI"],
            "gamma_flux_diag_SI": f_av["gamma_flux_diag_ref_SI"],
            "gamma_color_SI": f_av["gamma_color_SI"],
        }

    # Illustrative Yarkovsky scaling using Theta_ss DIRECTLY per PSJ/ad0226 Eqs. 1-5:
    #   f(Theta_ss) = Theta_ss / (2 + 2*Theta_ss + Theta_ss^2)
    #   a_T = 2*(1 - A)*F*f(Theta_ss)*cos(obliq) / (3*rho*D*c), da/dt = 2*a_T/n (max at |cos(obliq)|=1)
    gf = fit_fine["gamma_flux_cov2x2_SI"]
    gc = fit_fine["gamma_color_SI"]
    gmid = 0.5 * (gf + gc)
    yark = []
    for lbl, rho, A_b, a_au, D_km, gam_use, P_h in [
        (f"Illustrative D=10 km (Gamma_flux_cov={gf:.1f} SI)", 2000.0, 0.05, 2.7, 10.0, gf, 8.0),
        (f"Illustrative D=10 km (Gamma_color={gc:.1f} SI)",    2000.0, 0.05, 2.7, 10.0, gc, 8.0),
        (f"Illustrative D=3 km (Gamma_mid={gmid:.1f} SI)",     2000.0, 0.06, 2.5,  3.0, gmid, 6.0),
        (f"Illustrative D=1 km (Gamma_mid={gmid:.1f} SI)",     2000.0, 0.06, 2.5,  1.0, gmid, 6.0),
    ]:
        r_m = a_au * AU_M
        D_m = 1000.0 * D_km
        n_orb = math.sqrt(GM_SUN / (r_m ** 3))
        F_orb = S0_SOLAR / (a_au ** 2)
        Tss = ((1.0 - A_b) * F_orb / (EPS_EMISS * SIGMA_SB)) ** 0.25
        Th_ss = gam_use * math.sqrt(2.0 * math.pi / (P_h * 3600.0)) / (EPS_EMISS * SIGMA_SB * (Tss ** 3))
        f_Y = Th_ss / (2.0 + 2.0 * Th_ss + Th_ss * Th_ss)
        a_T = 2.0 * (1.0 - A_b) * F_orb * f_Y / (3.0 * rho * D_m * C_LIGHT)
        dadt_ms = 2.0 * a_T / n_orb
        yark.append({
            "case": lbl,
            "Theta_ss": round(Th_ss, 4),
            "f_Y_Theta_ss": round(f_Y, 4),
            "dadt_max_au_per_myr": float(f"{dadt_ms * (1e6 * YR_S) / AU_M:.4e}"),
            "dadt_max_m_per_yr": round(dadt_ms * YR_S, 3),
        })

    max_diff_dw3 = max(abs(f["dW3"] - c["dW3"]) for f, c in zip(grid_fine, grid_coarse))
    max_diff_dw4 = max(abs(f["dW4"] - c["dW4"]) for f, c in zip(grid_fine, grid_coarse))
    max_diff_dlnT = max(abs(f["dlnT"] - c["dlnT"]) for f, c in zip(grid_fine, grid_coarse))
    idx_match = bool(
        fit_fine["gamma_flux_cov2x2_SI"] == fit_coarse["gamma_flux_cov2x2_SI"]
        and fit_fine["gamma_color_SI"] == fit_coarse["gamma_color_SI"]
    )
    dark_exact_zero = bool(
        meta_fine["n_dark_ring_evals"] > 0
        and meta_coarse["n_dark_ring_evals"] > 0
        and meta_fine["max_dark_ring_u"] == 0.0
        and meta_coarse["max_dark_ring_u"] == 0.0
        and meta_fine["max_dark_ring_residual"] == 0.0
        and meta_coarse["max_dark_ring_residual"] == 0.0
    )
    res_ok = bool(
        meta_fine["max_equation_residual"] < 1e-12
        and meta_coarse["max_equation_residual"] < 1e-12
        and dark_exact_zero
    )
    grid_stable = bool(idx_match and res_ok and max_diff_dw3 < 1e-4 and max_diff_dw4 < 1e-4 and max_diff_dlnT < 1e-4)
    dark_clause = "exact u=0 on permanently dark rings" if dark_exact_zero else "NONZERO dark-ring u or residual"
    res_clause = (
        "global residual < 1e-12 across all rings"
        if res_ok
        else f"global residual = {max(meta_fine['max_equation_residual'], meta_coarse['max_equation_residual']):.3e}"
    )
    stab_clause = (
        f"{meta_coarse['nlon']}x{meta_coarse['nlat']} vs {meta_fine['nlon']}x{meta_fine['nlat']} stability verified"
        if grid_stable
        else f"{meta_coarse['nlon']}x{meta_coarse['nlat']} vs {meta_fine['nlon']}x{meta_fine['nlat']} stability FAILED"
    )
    solver_summary = f"Periodic semi-infinite Fourier Newton solver ({dark_clause}; {res_clause}; {stab_clause})"

    return {
        "certification_scope": "ILLUSTRATIVE_DIAGNOSTIC_ONLY_NOT_E2_TARGET",
        "solver_summary": solver_summary,
        "scope_note": (
            "Smooth-sphere 1D periodic Fourier TPM fits and maximum absolute diurnal Yarkovsky "
            "projections are illustrative diagnostic scales only. Quantitative thermal inertia, "
            "surface-roughness attribution, and orbital drift claims are explicitly withdrawn "
            "from the E2 certification target."
        ),
        "Tss_ref_K": Tss_ref,
        "attenuation_factor_empirical": atten,
        "within_bin_w3_w4_hc1_corr_range": [
            round(min(b["corr_w3_w4_hc1"] for b in period_bins), 4),
            round(max(b["corr_w3_w4_hc1"] for b in period_bins), 4),
        ],
        "solver_fine_240x48": meta_fine,
        "solver_coarse_120x24": meta_coarse,
        "grid_refinement_240x48_vs_120x24": {
            "max_abs_diff_dW3_mag": float(f"{max_diff_dw3:.3e}"),
            "max_abs_diff_dW4_mag": float(f"{max_diff_dw4:.3e}"),
            "max_abs_diff_dlnT": float(f"{max_diff_dlnT:.3e}"),
            "fitted_gamma_grid_indices_match": idx_match,
            "dark_rings_exact_zero": dark_exact_zero,
            "global_residual_lt_1e_12": res_ok,
        },
        "grid_stability_within_tolerance": grid_stable,
        "fit_exact_phase_20deg_240x48": fit_fine,
        "fit_exact_phase_20deg_120x24": fit_coarse,
        "fit_dlon_20deg_alpha_19p312deg_benchmark": fit_dlon20,
        "attenuation_sensitivity": atten_sens,
        "yarkovsky_convention": "Maximum absolute diurnal projection using direct Theta_ss in f(Theta_ss) = Theta_ss / (2 + 2*Theta_ss + Theta_ss^2) per PSJ/ad0226 Eqs. 1-5; circular orbit, rho=2000 kg/m^3, eps=0.9, |cos(obliq)|=1 (obliquities 0 and 180 deg have opposite signs); no orbital drift measured.",
        "yarkovsky_illustrative_max_scaling": yark,
    }


def _build_neatm_lookup():
    lat_n = np.linspace(-math.pi / 2.0 + 0.02, math.pi / 2.0 - 0.02, 24)
    lon_n = np.linspace(-math.pi / 2.0 + 0.02, math.pi / 2.0 - 0.02, 48)
    dlat = lat_n[1] - lat_n[0]
    dlon = lon_n[1] - lon_n[0]
    LA, LO = np.meshgrid(lat_n, lon_n, indexing="ij")
    nx_n = np.cos(LA) * np.cos(LO)
    ny_n = np.cos(LA) * np.sin(LO)
    da_n = np.cos(LA) * dlat * dlon
    ins_n = np.maximum(0.0, nx_n)
    Tss_g = np.linspace(130.0, 420.0, 117)
    alp_g = np.linspace(12.0, 34.0, 12)
    F3_g = np.zeros((len(alp_g), len(Tss_g)))
    F4_g = np.zeros((len(alp_g), len(Tss_g)))
    nu3, nu4 = C_LIGHT / (L3_UM * 1e-6), C_LIGHT / (L4_UM * 1e-6)
    for i, al in enumerate(alp_g):
        a = math.radians(al)
        mu = np.maximum(0.0, nx_n * math.cos(a) + ny_n * math.sin(a))
        m = (mu > 0.0) & (ins_n > 0.0)
        w = mu[m] * da_n[m]
        b_in = ins_n[m] ** 0.25
        for j, Ts in enumerate(Tss_g):
            T = Ts * b_in
            B3 = (2.0 * H_PLANCK * (nu3 ** 3) / (C_LIGHT ** 2)) / np.expm1(np.minimum(H_PLANCK * nu3 / (K_BOLTZ * T), 700.0))
            B4 = (2.0 * H_PLANCK * (nu4 ** 3) / (C_LIGHT ** 2)) / np.expm1(np.minimum(H_PLANCK * nu4 / (K_BOLTZ * T), 700.0))
            Teff = min(max(Ts * 0.85, 100.0), 800.0)
            c3 = math.exp(float(np.interp(math.log(Teff), np.log(TG_WRIGHT), np.log(FC3_WRIGHT))))
            c4 = float(np.interp(Teff, TG_WRIGHT, FC4_WRIGHT))
            F3_g[i, j] = EPS_EMISS * float(np.sum(B3 * w)) * 1e26 * c3 / F0_W3
            F4_g[i, j] = EPS_EMISS * float(np.sum(B4 * w)) * 1e26 * c4 / F0_W4

    def _neatm_mags(D_km, pV, eta, r_au, Delta_au, alpha_deg):
        A = 0.39 * pV
        Tss = (((1.0 - A) * S0_SOLAR) / (EPS_EMISS * SIGMA_SB * eta * (r_au ** 2))) ** 0.25
        al_c = min(max(alpha_deg, alp_g[0]), alp_g[-1])
        ia = max(0, min(int(np.searchsorted(alp_g, al_c)) - 1, len(alp_g) - 2))
        fa = (al_c - alp_g[ia]) / (alp_g[ia + 1] - alp_g[ia])
        f3v = (1.0 - fa) * float(np.interp(Tss, Tss_g, F3_g[ia])) + fa * float(np.interp(Tss, Tss_g, F3_g[ia + 1]))
        f4v = (1.0 - fa) * float(np.interp(Tss, Tss_g, F4_g[ia])) + fa * float(np.interp(Tss, Tss_g, F4_g[ia + 1]))
        g = (500.0 * D_km / (Delta_au * AU_M)) ** 2
        return -2.5 * math.log10(g * f3v), -2.5 * math.log10(g * f4v)

    return _neatm_mags


def run_neowise_v2_archive_forensics(data_dir, tamper_unswap_neowise=False):
    """
    Strictly separates ALL 4 archive diagnostics:
      (a) Conditional frame-count discordance (124/330 = 37.58% with Wilson 95% CIs + thresholds + spin split)
      (b) Forward NEATM tests on (b1) Masiero+2011 VizieR reconstruction, (b2) actual IRSA neowisesbpropv2
          parameters on all 1,435 strict pairs & 980 separated pairs (z=-1.432 -> -7.930 / -1.523 -> -10.190),
          and (b3) independent out-of-sample IRSA V2 non-Vaatainen pairs (292/652 W3, 303/660 W4, 443/486 agree)
      (c) Distinct NEW raw WISE All-Sky W3/W4/T_col measurement on Vaatainen's N=1,328 D&H subset
      (d) Per-object candidate assignment table & quarantine recommendation (no bulk automated swapping).
    """
    _neatm_mags = _build_neatm_lookup()

    # Load strict 1,435 IRSA V2.0 table
    strict_path = os.path.join(data_dir, "neowise_v2_irsa_strict_1435.csv")
    validate_csv_schema(strict_path, required_cols=INPUT_CSV_REQUIRED_COLS["neowise_v2_irsa_strict_1435.csv"], min_rows=1)
    strict_rows = []
    with open(strict_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            strict_rows.append({
                "num": int(r["number_mp"]), "dh_prog": int(r["dh_prog"]),
                "nw_S_E": int(r["nw_S_E"]), "nw_S_L": int(r["nw_S_L"]),
                "row1_is_early": int(r["row1_is_early"]),
                "v2_jd_E": float(r["v2_jd_E"]), "v2_jd_L": float(r["v2_jd_L"]),
                "v2_n1_E": int(r["v2_n1_E"]), "v2_n3_E": int(r["v2_n3_E"]), "v2_n4_E": int(r["v2_n4_E"]),
                "v2_n1_L": int(r["v2_n1_L"]), "v2_n3_L": int(r["v2_n3_L"]), "v2_n4_L": int(r["v2_n4_L"]),
                "v2_D_E": _fval(r["v2_D_E"]), "v2_pV_E": _fval(r["v2_pV_E"]), "v2_eta_E": _fval(r["v2_eta_E"]),
                "v2_ref_E": r["v2_ref_E"], "v2_fit_E": r["v2_fit_E"],
                "v2_D_L": _fval(r["v2_D_L"]), "v2_pV_L": _fval(r["v2_pV_L"]), "v2_eta_L": _fval(r["v2_eta_L"]),
                "v2_ref_L": r["v2_ref_L"], "v2_fit_L": r["v2_fit_L"],
                "as_nqual_E": int(r["as_nqual_E"]), "as_nqual_L": int(r["as_nqual_L"]),
                "as_ncl_E": int(r["as_ncl_E"]), "as_ncl_L": int(r["as_ncl_L"]),
                "as_side_E": int(r["as_side_E"]), "as_side_L": int(r["as_side_L"]),
                "as_w3_E": _fval(r["as_w3_E"]), "as_w4_E": _fval(r["as_w4_E"]),
                "as_w3_L": _fval(r["as_w3_L"]), "as_w4_L": _fval(r["as_w4_L"]),
                "as_r_E": _fval(r["as_r_E"]), "as_d_E": _fval(r["as_d_E"]), "as_a_E": _fval(r["as_a_E"]),
                "as_r_L": _fval(r["as_r_L"]), "as_d_L": _fval(r["as_d_L"]), "as_a_L": _fval(r["as_a_L"]),
                "as_S_E": _fval(r["as_S_E"]), "as_S_L": _fval(r["as_S_L"]),
                "mas_matched": int(r["mas_matched"]), "mas_rec_e_first": int(r["mas_rec_e_first"]),
                "mas_D_E": _fval(r["mas_D_E"]), "mas_pV_E": _fval(r["mas_pV_E"]), "mas_eta_E": _fval(r["mas_eta_E"]),
                "mas_D_L": _fval(r["mas_D_L"]), "mas_pV_L": _fval(r["mas_pV_L"]), "mas_eta_L": _fval(r["mas_eta_L"]),
                "mas_n1_E": int(r["mas_n1_E"]), "mas_n1_L": int(r["mas_n1_L"]),
            })

    # Load frozen 1,443 audit table for Masiero+2011 exact 580-pair reconstruction parity
    audit_path = os.path.join(data_dir, "neowise_v2_swap_audit.csv")
    validate_csv_schema(audit_path, required_cols=INPUT_CSV_REQUIRED_COLS["neowise_v2_swap_audit.csv"], min_rows=1)
    audit_1443_nums = set()
    mas_rows = []
    with open(audit_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            num = int(r["number_mp"])
            audit_1443_nums.add(num)
            mas_rows.append({
                "num": num, "dh_prog": int(r["dh_prog"]),
                "nw_nw3_E": int(r["nw_nw3_E"]), "nw_nw3_L": int(r["nw_nw3_L"]),
                "as_nraw_E": int(r["as_nraw_E"]), "as_nraw_L": int(r["as_nraw_L"]),
                "as_ncl_E": int(r["as_ncl_E"]), "as_ncl_L": int(r["as_ncl_L"]),
                "as_w3_E": _fval(r["as_w3_E"]), "as_w4_E": _fval(r["as_w4_E"]),
                "as_w3_L": _fval(r["as_w3_L"]), "as_w4_L": _fval(r["as_w4_L"]),
                "as_r_E": _fval(r["as_r_E"]), "as_d_E": _fval(r["as_d_E"]), "as_a_E": _fval(r["as_a_E"]),
                "as_r_L": _fval(r["as_r_L"]), "as_d_L": _fval(r["as_d_L"]), "as_a_L": _fval(r["as_a_L"]),
                "mas_matched": int(r["mas_matched"]), "mas_rec_e_first": int(r["mas_rec_e_first"]),
                "mas_D_E": _fval(r["mas_D_E"]), "mas_pV_E": _fval(r["mas_pV_E"]), "mas_eta_E": _fval(r["mas_eta_E"]),
                "mas_D_L": _fval(r["mas_D_L"]), "mas_pV_L": _fval(r["mas_pV_L"]), "mas_eta_L": _fval(r["mas_eta_L"]),
                "mas_n1_E": int(r["mas_n1_E"]), "mas_n1_L": int(r["mas_n1_L"]),
            })

    # Load out-of-sample non-Vaatainen IRSA V2 pairs (3,641 rows)
    oos_path = os.path.join(data_dir, "neowise_v2_irsa_oos_pairs.csv")
    validate_csv_schema(oos_path, required_cols=INPUT_CSV_REQUIRED_COLS["neowise_v2_irsa_oos_pairs.csv"], min_rows=1)
    oos_rows = []
    with open(oos_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oos_rows.append({
                "num": int(r["number_mp"]),
                "v2_n3_E": int(r["v2_n3_E"]), "v2_n4_E": int(r["v2_n4_E"]),
                "v2_n3_L": int(r["v2_n3_L"]), "v2_n4_L": int(r["v2_n4_L"]),
                "v2_D_E": _fval(r["v2_D_E"]), "v2_pV_E": _fval(r["v2_pV_E"]), "v2_eta_E": _fval(r["v2_eta_E"]),
                "v2_D_L": _fval(r["v2_D_L"]), "v2_pV_L": _fval(r["v2_pV_L"]), "v2_eta_L": _fval(r["v2_eta_L"]),
                "as_nqual_E": int(r["as_nqual_E"]), "as_nqual_L": int(r["as_nqual_L"]),
                "as_ncl_E": int(r["as_ncl_E"]), "as_ncl_L": int(r["as_ncl_L"]),
                "as_w3_E": _fval(r["as_w3_E"]), "as_w4_E": _fval(r["as_w4_E"]),
                "as_w3_L": _fval(r["as_w3_L"]), "as_w4_L": _fval(r["as_w4_L"]),
                "as_r_E": _fval(r["as_r_E"]), "as_d_E": _fval(r["as_d_E"]), "as_a_E": _fval(r["as_a_E"]),
                "as_r_L": _fval(r["as_r_L"]), "as_d_L": _fval(r["as_d_L"]), "as_a_L": _fval(r["as_a_L"]),
            })

    if tamper_unswap_neowise:
        for r in strict_rows:
            r["v2_n3_E"] = r["as_nqual_E"]
            r["v2_n3_L"] = r["as_nqual_L"]
        for r in oos_rows:
            r["v2_n3_E"] = r["as_nqual_E"]
            r["v2_n3_L"] = r["as_nqual_L"]
            r["v2_n4_E"] = r["as_nqual_E"]
            r["v2_n4_L"] = r["as_nqual_L"]

    # ---------------- (a) CONDITIONAL FRAME-COUNT DISCORDANCE (Strict 1,435 -> 1,350 quality -> 330 |dN|>=4) ----------------
    fc_pairs = [r for r in strict_rows if r["as_nqual_E"] >= 3 and r["as_nqual_L"] >= 3]
    nums_fc = np.array([r["num"] for r in fc_pairs], dtype=np.int64)
    dn_nw = np.array([r["v2_n3_E"] - r["v2_n3_L"] for r in fc_pairs], dtype=np.float64)
    dn_as = np.array([r["as_nqual_E"] - r["as_nqual_L"] for r in fc_pairs], dtype=np.float64)
    prog_fc = np.array([r["dh_prog"] for r in fc_pairs], dtype=np.int64)

    big4 = (np.abs(dn_nw) >= 4) & (np.abs(dn_as) >= 4)
    opp_all = int(np.sum(dn_nw[big4] * dn_as[big4] < 0))
    n_big4 = int(big4.sum())
    wlo_all, whi_all = wilson_ci(opp_all, n_big4)

    num_bins_out = []
    for lbl, lo, hi in [("<2,000", 1, 2000), ("2,000-10,000", 2000, 10000), ("10,000-50,000", 10000, 50000), (">=50,000", 50000, 10000000)]:
        m = big4 & (nums_fc >= lo) & (nums_fc < hi)
        n_b = int(m.sum())
        opp = int(np.sum(dn_nw[m] * dn_as[m] < 0))
        corr = float(np.corrcoef(dn_nw[m], dn_as[m])[0, 1]) if n_b >= 3 else float("nan")
        wlo, whi = wilson_ci(opp, n_b)
        num_bins_out.append({
            "sample": "vaatainen_strict_1435", "bin": lbl, "n": n_b, "n_opposite": opp,
            "opposite_frac": round(opp / float(n_b), 4) if n_b > 0 else 0.0,
            "wilson_95_lo": round(wlo, 4), "wilson_95_hi": round(whi, 4),
            "corr_dn": round(corr, 4) if math.isfinite(corr) else None,
        })

    thresh_sens = {}
    for th in (2, 3, 4, 5, 6, 8):
        mt = (np.abs(dn_nw) >= th) & (np.abs(dn_as) >= th)
        nt = int(mt.sum())
        ot = int(np.sum(dn_nw[mt] * dn_as[mt] < 0))
        lo_t, hi_t = wilson_ci(ot, nt)
        thresh_sens[f"abs_dN_ge_{th}"] = {
            "n": nt, "n_opposite": ot,
            "opposite_frac": round(ot / float(nt), 4) if nt > 0 else 0.0,
            "wilson_95_lo": round(lo_t, 4), "wilson_95_hi": round(hi_t, 4),
        }

    # Spin breakdown inside the 330 selected pairs
    m_p330 = big4 & (prog_fc > 0)
    m_r330 = big4 & (prog_fc < 0)
    spin_breakdown_330 = {
        "prograde_n": int(m_p330.sum()), "prograde_n_opposite": int(np.sum(dn_nw[m_p330] * dn_as[m_p330] < 0)),
        "retrograde_n": int(m_r330.sum()), "retrograde_n_opposite": int(np.sum(dn_nw[m_r330] * dn_as[m_r330] < 0)),
    }

    # ---------------- (b1) MASIERO+2011 VIZIER FIRST-15,000-ROW RECONSTRUCTION ----------------
    mas_pts = []
    for r in mas_rows:
        if r["mas_matched"] != 1 or r["as_ncl_E"] < 3 or r["as_ncl_L"] < 3:
            continue
        if not (math.isfinite(r["as_w3_E"]) and math.isfinite(r["as_w3_L"])):
            continue
        D_avg = 0.5 * (r["mas_D_E"] + r["mas_D_L"])
        pV_avg = 0.5 * (r["mas_pV_E"] + r["mas_pV_L"])
        eta_avg = 0.5 * (r["mas_eta_E"] + r["mas_eta_L"])
        b3E, _ = _neatm_mags(D_avg, pV_avg, eta_avg, r["as_r_E"], r["as_d_E"], r["as_a_E"])
        b3L, _ = _neatm_mags(D_avg, pV_avg, eta_avg, r["as_r_L"], r["as_d_L"], r["as_a_L"])
        base_dw3 = b3E - b3L

        p3E_as, p4E_as = _neatm_mags(r["mas_D_E"], r["mas_pV_E"], r["mas_eta_E"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
        p3L_as, p4L_as = _neatm_mags(r["mas_D_L"], r["mas_pV_L"], r["mas_eta_L"], r["as_r_L"], r["as_d_L"], r["as_a_L"])
        p3E_sw, p4E_sw = _neatm_mags(r["mas_D_L"], r["mas_pV_L"], r["mas_eta_L"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
        p3L_sw, p4L_sw = _neatm_mags(r["mas_D_E"], r["mas_pV_E"], r["mas_eta_E"], r["as_r_L"], r["as_d_L"], r["as_a_L"])

        obs_dw3 = r["as_w3_E"] - r["as_w3_L"]
        obs_dw4 = r["as_w4_E"] - r["as_w4_L"]
        as_dw3 = p3E_as - p3L_as; as_dw4 = p4E_as - p4L_as
        sw_dw3 = p3E_sw - p3L_sw; sw_dw4 = p4E_sw - p4L_sw
        if tamper_unswap_neowise:
            obs_dw3 = as_dw3; obs_dw4 = as_dw4
        obs_res3 = obs_dw3 - base_dw3
        mas_res3 = as_dw3 - base_dw3
        err_as = math.hypot(obs_dw3 - as_dw3, obs_dw4 - as_dw4)
        err_sw = math.hypot(obs_dw3 - sw_dw3, obs_dw4 - sw_dw4)
        mas_pts.append({
            "num": r["num"], "dh_prog": r["dh_prog"],
            "mas_eta_E": r["mas_eta_E"], "mas_eta_L": r["mas_eta_L"],
            "mas_rec_e_first": r["mas_rec_e_first"],
            "mas_n1_sum": r["mas_n1_E"] + r["mas_n1_L"],
            "obs_res3": obs_res3, "mas_res3": mas_res3,
            "sep_mag": abs(as_dw3 - sw_dw3),
            "sw_wins": 1 if err_sw < err_as else 0,
            "dn_nw": r["nw_nw3_E"] - r["nw_nw3_L"],
            "dn_as": r["as_nraw_E"] - r["as_nraw_L"],
        })

    bim_pts = [x for x in mas_pts if abs(x["obs_res3"]) > 0.15]
    bim_ratios = np.array([x["mas_res3"] / x["obs_res3"] for x in bim_pts], dtype=np.float64)
    pos_br = [x for x, rt in zip(bim_pts, bim_ratios) if rt > 0.25]
    neg_br = [x for x, rt in zip(bim_pts, bim_ratios) if rt < -0.25]
    inter_br = [x for x, rt in zip(bim_pts, bim_ratios) if abs(rt) <= 0.25]
    valley_br = [x for x, rt in zip(bim_pts, bim_ratios) if abs(rt) <= 0.10]

    def _branch_line(pts, sign_unit):
        if len(pts) < 5:
            return {"n": len(pts), "pearson_r": None, "slope": None, "intercept_mag": None, "rms_about_unit_line_mag": None}
        xs = np.array([p["obs_res3"] for p in pts], dtype=np.float64)
        ys = np.array([p["mas_res3"] for p in pts], dtype=np.float64)
        sl, ic = np.polyfit(xs, ys, 1)
        rms_u = float(np.sqrt(np.mean((ys - sign_unit * xs) ** 2)))
        return {
            "n": int(len(pts)),
            "pearson_r": round(float(np.corrcoef(xs, ys)[0, 1]), 6),
            "slope": round(float(sl), 5),
            "intercept_mag": round(float(ic), 5),
            "rms_about_unit_line_mag": round(rms_u, 5),
        }

    def _eta_contrast(sub_pts, e_key, l_key, flip_nums=None):
        flip_nums = flip_nums or set()
        pr = []; re_ = []
        for x in sub_pts:
            d = x[e_key] - x[l_key]
            if x["num"] in flip_nums:
                d = -d
            if x["dh_prog"] > 0:
                pr.append(d)
            else:
                re_.append(d)
        if len(pr) < 5 or len(re_) < 5:
            return {"n": len(sub_pts), "n_prog": len(pr), "n_retr": len(re_), "est": None, "se": None, "z": None}
        pr = np.array(pr, dtype=np.float64)
        re_ = np.array(re_, dtype=np.float64)
        lag = 0.5 * (float(pr.mean()) - float(re_.mean()))
        side = 0.5 * (float(pr.mean()) + float(re_.mean()))
        se = 0.5 * math.hypot(float(pr.std(ddof=1)) / math.sqrt(len(pr)), float(re_.std(ddof=1)) / math.sqrt(len(re_)))
        return {
            "n": int(len(sub_pts)), "n_prog": int(len(pr)), "n_retr": int(len(re_)),
            "mean_prog_E_minus_L": round(float(pr.mean()), 6),
            "mean_retr_E_minus_L": round(float(re_.mean()), 6),
            "est": round(lag, 6), "se": round(se, 6), "z": round(lag / se, 3),
            "side_term": round(side, 6), "side_z": round(side / se, 2),
        }

    mas_sep = [x for x in mas_pts if x["sep_mag"] > 0.15]
    mas_ret = [x for x in mas_sep if x["sw_wins"] == 0]
    mas_rev = [x for x in mas_sep if x["sw_wins"] == 1]
    mas_rev_nums = {x["num"] for x in mas_rev}
    mas_both_128 = [x for x in mas_sep if abs(x["dn_nw"]) >= 4 and abs(x["dn_as"]) >= 4]
    mas_row1_e = [x for x in mas_sep if x["mas_rec_e_first"] == 1]
    mas_row2_e = [x for x in mas_sep if x["mas_rec_e_first"] == 0]
    mas_now1 = [x for x in mas_sep if x["mas_n1_sum"] == 0]
    mas_hasw1 = [x for x in mas_sep if x["mas_n1_sum"] > 0]

    # ---------------- (b2) ACTUAL LIVE NASA/IPAC IRSA neowisesbpropv2 V2.0 PARAMETERS ON STRICT 1,435 PAIRS ----------------
    v2_clean = []
    v2_sep_980 = []
    v2_rev_391 = set()
    v2_rev_allclean = set()
    cnt_330_rows = []
    cnt_rev_124 = set()
    cand_rows_export = []
    n_mas580_has_mas14 = 0
    n_mas580_eta_diff_epochs = 0
    v2_on_mas580_sep = []

    for r in strict_rows:
        dn_nw_i = r["v2_n3_E"] - r["v2_n3_L"]
        dn_as_i = r["as_nqual_E"] - r["as_nqual_L"]
        pass_cnt = (r["as_nqual_E"] >= 3 and r["as_nqual_L"] >= 3 and abs(dn_nw_i) >= 4 and abs(dn_as_i) >= 4)
        cnt_discord = bool(pass_cnt and (dn_nw_i * dn_as_i < 0))
        if pass_cnt:
            cnt_330_rows.append(r)
            if cnt_discord:
                cnt_rev_124.add(r["num"])

        sep_mag = float("nan")
        err_as = float("nan")
        err_sw = float("nan")
        model_pref = "untested"
        pass_mod = False
        if r["as_ncl_E"] >= 3 and r["as_ncl_L"] >= 3 and r["as_side_E"] * r["as_side_L"] == -1:
            if all(math.isfinite(r[k]) for k in ("v2_D_E", "v2_pV_E", "v2_eta_E", "v2_D_L", "v2_pV_L", "v2_eta_L", "as_w3_E", "as_w3_L", "as_w4_E", "as_w4_L")):
                p3E_as, p4E_as = _neatm_mags(r["v2_D_E"], r["v2_pV_E"], r["v2_eta_E"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
                p3L_as, p4L_as = _neatm_mags(r["v2_D_L"], r["v2_pV_L"], r["v2_eta_L"], r["as_r_L"], r["as_d_L"], r["as_a_L"])
                p3E_sw, p4E_sw = _neatm_mags(r["v2_D_L"], r["v2_pV_L"], r["v2_eta_L"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
                p3L_sw, p4L_sw = _neatm_mags(r["v2_D_E"], r["v2_pV_E"], r["v2_eta_E"], r["as_r_L"], r["as_d_L"], r["as_a_L"])
                as_dw3 = p3E_as - p3L_as; as_dw4 = p4E_as - p4L_as
                sw_dw3 = p3E_sw - p3L_sw; sw_dw4 = p4E_sw - p4L_sw
                obs_dw3 = r["as_w3_E"] - r["as_w3_L"]; obs_dw4 = r["as_w4_E"] - r["as_w4_L"]
                if tamper_unswap_neowise:
                    obs_dw3 = as_dw3; obs_dw4 = as_dw4
                err_as = math.hypot(obs_dw3 - as_dw3, obs_dw4 - as_dw4)
                err_sw = math.hypot(obs_dw3 - sw_dw3, obs_dw4 - sw_dw4)
                sep_mag = abs(as_dw3 - sw_dw3)
                v2_clean.append(r)
                sw_wins = (err_sw < err_as)
                if sw_wins:
                    v2_rev_allclean.add(r["num"])
                if sep_mag > 0.15:
                    pass_mod = True
                    v2_sep_980.append(r)
                    model_pref = "candidate_reversed" if sw_wins else "candidate_retained"
                    if sw_wins:
                        v2_rev_391.add(r["num"])
                else:
                    model_pref = "ambiguous_low_model_separation"

                # Version-substitution check on the 580 Masiero+2011 matched subset
                if r["mas_matched"] == 1:
                    if ("Mas14" in r["v2_ref_E"]) or ("Mas14" in r["v2_ref_L"]):
                        n_mas580_has_mas14 += 1
                    if abs(r["v2_eta_E"] - r["mas_eta_E"]) > 1e-4:
                        n_mas580_eta_diff_epochs += 1
                    if abs(r["v2_eta_L"] - r["mas_eta_L"]) > 1e-4:
                        n_mas580_eta_diff_epochs += 1
                    if sep_mag > 0.15:
                        v2_on_mas580_sep.append((r, sw_wins))

        # Preserve ambiguity explicitly in candidate status
        if pass_cnt and pass_mod:
            if cnt_discord and model_pref == "candidate_reversed":
                status_lbl = "candidate_reversed_both_count_and_model"
            elif (not cnt_discord) and model_pref == "candidate_retained":
                status_lbl = "candidate_retained_both_count_and_model"
            else:
                status_lbl = "ambiguous_count_model_conflict"
        elif pass_mod:
            status_lbl = model_pref
        elif pass_cnt:
            status_lbl = "candidate_reversed_count_only" if cnt_discord else "candidate_retained_count_only"
        else:
            status_lbl = "ambiguous_insufficient_margin"

        cand_rows_export.append({
            "number_mp": r["num"], "v2_ref_E": r["v2_ref_E"], "v2_ref_L": r["v2_ref_L"],
            "v2_jd_E": f"{r['v2_jd_E']:.7f}", "v2_jd_L": f"{r['v2_jd_L']:.7f}",
            "v2_eta_E": f"{r['v2_eta_E']:.4f}", "v2_eta_L": f"{r['v2_eta_L']:.4f}",
            "dn_v2_w3": dn_nw_i, "dn_allsky_qual": dn_as_i,
            "model_sep_w3_mag": "" if not math.isfinite(sep_mag) else f"{sep_mag:.4f}",
            "err_as_distributed_mag": "" if not math.isfinite(err_as) else f"{err_as:.4f}",
            "err_reversed_mag": "" if not math.isfinite(err_sw) else f"{err_sw:.4f}",
            "candidate_status": status_lbl,
        })

    v2_mas580_ret = [x[0] for x in v2_on_mas580_sep if not x[1]]
    v2_mas580_rev = [x[0] for x in v2_on_mas580_sep if x[1]]

    # ---------------- (b3) INDEPENDENT OUT-OF-SAMPLE IRSA V2 NON-VAATAINEN PAIRS (N=3,641) ----------------
    oos_q3 = [r for r in oos_rows if r["as_nqual_E"] >= 3 and r["as_nqual_L"] >= 3]
    oos_w3_big = [r for r in oos_q3 if abs(r["v2_n3_E"] - r["v2_n3_L"]) >= 4 and abs(r["as_nqual_E"] - r["as_nqual_L"]) >= 4]
    oos_w3_opp = sum(1 for r in oos_w3_big if (r["v2_n3_E"] - r["v2_n3_L"]) * (r["as_nqual_E"] - r["as_nqual_L"]) < 0)
    oos_w3_lo, oos_w3_hi = wilson_ci(oos_w3_opp, len(oos_w3_big))

    oos_w4_big = [r for r in oos_q3 if abs(r["v2_n4_E"] - r["v2_n4_L"]) >= 4 and abs(r["as_nqual_E"] - r["as_nqual_L"]) >= 4]
    oos_w4_opp = sum(1 for r in oos_w4_big if (r["v2_n4_E"] - r["v2_n4_L"]) * (r["as_nqual_E"] - r["as_nqual_L"]) < 0)
    oos_w4_lo, oos_w4_hi = wilson_ci(oos_w4_opp, len(oos_w4_big))

    oos_cl_big = [r for r in oos_rows if r["as_ncl_E"] >= 3 and r["as_ncl_L"] >= 3 and abs(r["v2_n3_E"] - r["v2_n3_L"]) >= 4 and abs(r["as_ncl_E"] - r["as_ncl_L"]) >= 4]
    oos_cl_opp = sum(1 for r in oos_cl_big if (r["v2_n3_E"] - r["v2_n3_L"]) * (r["as_ncl_E"] - r["as_ncl_L"]) < 0)

    oos_bins = []
    for lbl, lo, hi in [("<2,000", 1, 2000), ("2,000-10,000", 2000, 10000), ("10,000-50,000", 10000, 50000), (">=50,000", 50000, 10000000)]:
        sub = [r for r in oos_w3_big if lo <= r["num"] < hi]
        nb = len(sub)
        op = sum(1 for r in sub if (r["v2_n3_E"] - r["v2_n3_L"]) * (r["as_nqual_E"] - r["as_nqual_L"]) < 0)
        wlo, whi = wilson_ci(op, nb)
        oos_bins.append({
            "sample": "irsa_v2_oos_non_vaatainen", "bin": lbl, "n": nb, "n_opposite": op,
            "opposite_frac": round(op / float(nb), 4) if nb > 0 else 0.0,
            "wilson_95_lo": round(wlo, 4), "wilson_95_hi": round(whi, 4),
            "corr_dn": None,
        })

    oos_fwd_n = 0
    oos_both = []
    for r in oos_rows:
        if r["as_ncl_E"] >= 3 and r["as_ncl_L"] >= 3 and 12.0 <= r["as_a_E"] <= 34.0 and 12.0 <= r["as_a_L"] <= 34.0:
            if all(math.isfinite(r[k]) for k in ("v2_D_E", "v2_pV_E", "v2_eta_E", "v2_D_L", "v2_pV_L", "v2_eta_L", "as_w3_E", "as_w3_L", "as_w4_E", "as_w4_L")):
                oos_fwd_n += 1
                p3E_as, p4E_as = _neatm_mags(r["v2_D_E"], r["v2_pV_E"], r["v2_eta_E"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
                p3L_as, p4L_as = _neatm_mags(r["v2_D_L"], r["v2_pV_L"], r["v2_eta_L"], r["as_r_L"], r["as_d_L"], r["as_a_L"])
                p3E_sw, p4E_sw = _neatm_mags(r["v2_D_L"], r["v2_pV_L"], r["v2_eta_L"], r["as_r_E"], r["as_d_E"], r["as_a_E"])
                p3L_sw, p4L_sw = _neatm_mags(r["v2_D_E"], r["v2_pV_E"], r["v2_eta_E"], r["as_r_L"], r["as_d_L"], r["as_a_L"])
                as_dw3 = p3E_as - p3L_as; as_dw4 = p4E_as - p4L_as
                sw_dw3 = p3E_sw - p3L_sw; sw_dw4 = p4E_sw - p4L_sw
                obs_dw3 = r["as_w3_E"] - r["as_w3_L"]; obs_dw4 = r["as_w4_E"] - r["as_w4_L"]
                if tamper_unswap_neowise:
                    obs_dw3 = as_dw3; obs_dw4 = as_dw4
                err_as = math.hypot(obs_dw3 - as_dw3, obs_dw4 - as_dw4)
                err_sw = math.hypot(obs_dw3 - sw_dw3, obs_dw4 - sw_dw4)
                dn_nw_o = r["v2_n3_E"] - r["v2_n3_L"]; dn_as_o = r["as_nqual_E"] - r["as_nqual_L"]
                if abs(dn_nw_o) >= 4 and abs(dn_as_o) >= 4 and abs(as_dw3 - sw_dw3) > 0.15:
                    oos_both.append((dn_nw_o * dn_as_o < 0, err_sw < err_as,
                                     abs(obs_dw3 - as_dw3), abs(obs_dw3 - sw_dw3),
                                     abs(obs_dw4 - as_dw4), abs(obs_dw4 - sw_dw4)))

    oos_ret_both = sum(1 for c, m, *_ in oos_both if not c and not m)
    oos_rev_both = sum(1 for c, m, *_ in oos_both if c and m)
    oos_cnt_only = sum(1 for c, m, *_ in oos_both if c and not m)
    oos_mod_only = sum(1 for c, m, *_ in oos_both if not c and m)
    oos_cr = [x for x in oos_both if x[0]]
    oos_ca = [x for x in oos_both if not x[0]]

    # ---------------- (c) DISTINCT NEW RAW WISE ALL-SKY OBSERVABLE ON VAATAINEN'S N=1,328 D&H SUBSET ----------------
    vaat_raw = []
    vaat_raw_nums = set()
    for r in strict_rows:
        if r["as_ncl_E"] >= 3 and r["as_ncl_L"] >= 3 and r["as_side_E"] * r["as_side_L"] == -1:
            vaat_raw_nums.add(r["num"])
            if r["as_side_E"] == 1:
                p_r = (r["as_w3_E"], r["as_w4_E"], r["as_r_E"], r["as_d_E"], r["as_a_E"], r["as_S_E"])
                m_r = (r["as_w3_L"], r["as_w4_L"], r["as_r_L"], r["as_d_L"], r["as_a_L"], r["as_S_L"])
            else:
                p_r = (r["as_w3_L"], r["as_w4_L"], r["as_r_L"], r["as_d_L"], r["as_a_L"], r["as_S_L"])
                m_r = (r["as_w3_E"], r["as_w4_E"], r["as_r_E"], r["as_d_E"], r["as_a_E"], r["as_S_E"])
            sgn = float(r["dh_prog"])
            dw3 = sgn * ((p_r[0] - 5.0 * math.log10(p_r[3])) - (m_r[0] - 5.0 * math.log10(m_r[3])))
            dw4 = sgn * ((p_r[1] - 5.0 * math.log10(p_r[3])) - (m_r[1] - 5.0 * math.log10(m_r[3])))
            dlnS = sgn * math.log(p_r[5] / m_r[5])
            dlnr = sgn * math.log(p_r[2] / m_r[2])
            dph = sgn * (p_r[4] - m_r[4])
            vaat_raw.append((sgn, dw3, dw4, dlnS, dlnr, dph))

    VR = np.array(vaat_raw, dtype=np.float64)
    X_vr = np.column_stack([np.ones(len(VR)), VR[:, 0], VR[:, 4], VR[:, 5]])
    vaat_raw_res = {
        "observable_note": "Distinct NEW raw WISE All-Sky W3/W4/T_col observable (different quantity, estimator, and geometry treatment from NEOWISE V2.0 beaming parameter eta; NEVER equate W3 z=-25.60 with V2.0 eta z=-1.432).",
        "n_pairs": int(len(VR)),
        "unaltered_v2_eta_on_same_1328": _eta_contrast(v2_clean, "v2_eta_E", "v2_eta_L"),
    }
    for ci, name in [(1, "dw3"), (2, "dw4"), (3, "dlnS")]:
        b, se = hc1_ols(X_vr, VR[:, ci])
        pr_m = VR[:, 0] > 0; re_m = VR[:, 0] < 0
        bp, sep = hc1_ols(np.column_stack([np.ones(pr_m.sum()), VR[pr_m, 4], VR[pr_m, 5]]), VR[pr_m, ci])
        br, ser = hc1_ols(np.column_stack([np.ones(re_m.sum()), VR[re_m, 4], VR[re_m, 5]]), VR[re_m, ci])
        vaat_raw_res[name] = {
            "est": round(float(b[0]), 6), "se": round(float(se[0]), 6), "z": round(float(b[0] / se[0]), 3),
            "prograde_est": round(float(bp[0]), 6), "prograde_z": round(float(bp[0] / sep[0]), 3),
            "retrograde_est": round(float(br[0]), 6), "retrograde_z": round(float(br[0] / ser[0]), 3),
        }

    # Extreme frame-count witnesses (dated witness subset)
    witnesses = []
    for r in fc_pairs:
        d_nw = r["v2_n3_E"] - r["v2_n3_L"]
        d_as = r["as_nqual_E"] - r["as_nqual_L"]
        err_same = abs(r["v2_n3_E"] - r["as_nqual_E"]) + abs(r["v2_n3_L"] - r["as_nqual_L"])
        err_swap = abs(r["v2_n3_E"] - r["as_nqual_L"]) + abs(r["v2_n3_L"] - r["as_nqual_E"])
        if abs(d_nw) >= 8 and err_swap + 4 < err_same and d_nw * d_as < 0:
            witnesses.append({
                "number_mp": r["num"],
                "v2_n3_E": r["v2_n3_E"], "v2_n3_L": r["v2_n3_L"],
                "allsky_qual_E": r["as_nqual_E"], "allsky_qual_L": r["as_nqual_L"],
            })

    summary = {
        "operational_recommendation": {
            "bulk_automated_swapping_recommended": False,
            "guidance": "Quarantine ambiguous paired NEOWISE V2.0 dates or verify against dated WISE All-Sky single exposures; preserve per-object ambiguity. No catalog-wide automated corrective map is validated.",
        },
        "diagnostic_1_conditional_count_discordance": {
            "scope_note": "Conditional discrepancy fraction among pairs with >=3 quality frames/visit and |dN|>=4 in both catalogs; NOT a catalog-wide swap census.",
            "n_strict_pairs": int(len(strict_rows)),
            "n_quality_ge3_per_visit": int(len(fc_pairs)),
            "overall_corr_dn_1350": round(float(np.corrcoef(dn_nw, dn_as)[0, 1]), 6),
            "n_selected_abs_dN_ge4": n_big4,
            "n_opposite_sign": opp_all,
            "opposite_sign_frac": round(opp_all / float(n_big4), 6) if n_big4 > 0 else 0.0,
            "wilson_95_ci": [round(wlo_all, 4), round(whi_all, 4)],
            "corr_within_330": round(float(np.corrcoef(dn_nw[big4], dn_as[big4])[0, 1]), 5) if n_big4 >= 3 else None,
            "spin_breakdown_within_330": spin_breakdown_330,
            "by_asteroid_number": num_bins_out,
            "threshold_sensitivity": thresh_sens,
            "selected_witnesses_top10": witnesses[:10],
        },
        "diagnostic_2a_masiero2011_reconstruction": {
            "scope_note": "First 15,000 VizieR J/ApJ/741/68/table1 rows matched to frozen opposite-side pairs (580 clean matches); unit lines are reference guides, not exact identities.",
            "n_masiero_matched": int(len(mas_pts)),
            "n_bimodal_abs_obs_res_gt_0p15": int(len(bim_pts)),
            "positive_branch_gt_0p25": _branch_line(pos_br, +1.0),
            "negative_branch_lt_m0p25": _branch_line(neg_br, -1.0),
            "n_intermediate_abs_le_0p25": int(len(inter_br)),
            "n_valley_abs_le_0p10": int(len(valley_br)),
            "model_separated_gt_0p15": {
                "n_total": int(len(mas_sep)),
                "assignment_spin_blind_note": "Photometric candidate assignment uses zero spin input; downstream eta statistics condition on selected labels and share WISE/model inputs.",
                "as_distributed_preferred": _eta_contrast(mas_ret, "mas_eta_E", "mas_eta_L"),
                "reversal_preferred": _eta_contrast(mas_rev, "mas_eta_E", "mas_eta_L"),
                "all_447_before_reversal": _eta_contrast(mas_sep, "mas_eta_E", "mas_eta_L"),
                "all_447_after_reversal": _eta_contrast(mas_sep, "mas_eta_E", "mas_eta_L", mas_rev_nums),
                "count_and_model_overlap_128": {
                    "n_both": int(len(mas_both_128)),
                    "retain_both": int(sum(1 for x in mas_both_128 if x["dn_nw"] * x["dn_as"] > 0 and x["sw_wins"] == 0)),
                    "reverse_both": int(sum(1 for x in mas_both_128 if x["dn_nw"] * x["dn_as"] < 0 and x["sw_wins"] == 1)),
                    "count_only_reverse": int(sum(1 for x in mas_both_128 if x["dn_nw"] * x["dn_as"] < 0 and x["sw_wins"] == 0)),
                    "model_only_reverse": int(sum(1 for x in mas_both_128 if x["dn_nw"] * x["dn_as"] > 0 and x["sw_wins"] == 1)),
                },
                "vizier_recno_early_first_split": {
                    "n_recno_early_first": int(len(mas_row1_e)),
                    "n_reversed_recno_early_first": int(sum(x["sw_wins"] for x in mas_row1_e)),
                    "one_sided_95_upper_limit": round(1.0 - (0.05 ** (1.0 / len(mas_row1_e))), 4) if mas_row1_e else None,
                    "n_recno_late_first": int(len(mas_row2_e)),
                    "n_reversed_recno_late_first": int(sum(x["sw_wins"] for x in mas_row2_e)),
                },
                "w1_count_split": {
                    "n_no_w1": int(len(mas_now1)), "n_reversed_no_w1": int(sum(x["sw_wins"] for x in mas_now1)),
                    "frac_reversed_no_w1": round(sum(x["sw_wins"] for x in mas_now1) / float(len(mas_now1)), 4) if mas_now1 else None,
                    "n_has_w1": int(len(mas_hasw1)), "n_reversed_has_w1": int(sum(x["sw_wins"] for x in mas_hasw1)),
                    "frac_reversed_has_w1": round(sum(x["sw_wins"] for x in mas_hasw1) / float(len(mas_hasw1)), 4) if mas_hasw1 else None,
                },
            },
        },
        "diagnostic_2b_actual_irsa_v2_parameters": {
            "scope_note": "Exact NASA/IPAC IRSA neowisesbpropv2 V2.0 parameters holding the original Vaatainen beaming-parameter outcome and estimator fixed. Diagnostic reassignment evidence only; no exact fraction of the original collapse is causally attributed.",
            "version_substitution_on_580_masiero_matches": {
                "n_pairs_with_at_least_one_mas14_row": int(n_mas580_has_mas14),
                "n_epochs_eta_differs_from_masiero2011_out_of_1160": int(n_mas580_eta_diff_epochs),
                "n_v2_model_separated": int(len(v2_on_mas580_sep)),
                "v2_as_distributed_preferred": _eta_contrast(v2_mas580_ret, "v2_eta_E", "v2_eta_L"),
                "v2_reversal_preferred": _eta_contrast(v2_mas580_rev, "v2_eta_E", "v2_eta_L"),
            },
            "original_strict_1435_unaltered": _eta_contrast(strict_rows, "v2_eta_E", "v2_eta_L"),
            "policy_count_330_reverse_124": {
                "original": _eta_contrast(cnt_330_rows, "v2_eta_E", "v2_eta_L"),
                "reassigned": _eta_contrast(cnt_330_rows, "v2_eta_E", "v2_eta_L", cnt_rev_124),
            },
            "policy_all_1435_reverse_124_count": {
                "original": _eta_contrast(strict_rows, "v2_eta_E", "v2_eta_L"),
                "reassigned": _eta_contrast(strict_rows, "v2_eta_E", "v2_eta_L", cnt_rev_124),
            },
            "policy_v2_model_separated_980_reverse_391": {
                "n_retained": int(len(v2_sep_980) - len(v2_rev_391)),
                "n_reversed": int(len(v2_rev_391)),
                "original": _eta_contrast(v2_sep_980, "v2_eta_E", "v2_eta_L"),
                "reassigned": _eta_contrast(v2_sep_980, "v2_eta_E", "v2_eta_L", v2_rev_391),
            },
            "policy_all_1435_reverse_391_v2_separated": {
                "n_reversed": int(len(v2_rev_391)),
                "original": _eta_contrast(strict_rows, "v2_eta_E", "v2_eta_L"),
                "reassigned": _eta_contrast(strict_rows, "v2_eta_E", "v2_eta_L", v2_rev_391),
            },
            "policy_all_clean_1328_choose_closer_v2_model": {
                "n_reversed": int(len(v2_rev_allclean)),
                "original": _eta_contrast(v2_clean, "v2_eta_E", "v2_eta_L"),
                "reassigned": _eta_contrast(v2_clean, "v2_eta_E", "v2_eta_L", v2_rev_allclean),
            },
        },
        "diagnostic_2c_irsa_v2_out_of_sample_non_vaatainen": {
            "scope_note": "Independent IRSA neowisesbpropv2 main-belt pairs excluding all 14,833 Vaatainen first-epoch asteroid numbers (140-210 d separation).",
            "n_oos_pairs_total": int(len(oos_rows)),
            "n_quality_ge3_both_visits": int(len(oos_q3)),
            "w3_count_discordance_ge4": {
                "n": int(len(oos_w3_big)), "n_opposite": int(oos_w3_opp),
                "opposite_frac": round(oos_w3_opp / float(len(oos_w3_big)), 4) if oos_w3_big else 0.0,
                "wilson_95_ci": [round(oos_w3_lo, 4), round(oos_w3_hi, 4)],
                "by_asteroid_number": oos_bins,
            },
            "w4_count_discordance_ge4": {
                "n": int(len(oos_w4_big)), "n_opposite": int(oos_w4_opp),
                "opposite_frac": round(oos_w4_opp / float(len(oos_w4_big)), 4) if oos_w4_big else 0.0,
                "wilson_95_ci": [round(oos_w4_lo, 4), round(oos_w4_hi, 4)],
            },
            "clean_w3_count_discordance_ge4": {
                "n": int(len(oos_cl_big)), "n_opposite": int(oos_cl_opp),
                "opposite_frac": round(oos_cl_opp / float(len(oos_cl_big)), 4) if oos_cl_big else 0.0,
            },
            "forward_model_control_and_agreement": {
                "n_clean_phase_12_34": int(oos_fwd_n),
                "n_pass_both_count_and_model": int(len(oos_both)),
                "n_agree": int(oos_ret_both + oos_rev_both),
                "agree_frac": round((oos_ret_both + oos_rev_both) / float(len(oos_both)), 4) if oos_both else 0.0,
                "n_retained_both": int(oos_ret_both), "n_reversed_both": int(oos_rev_both),
                "n_count_only_reversed": int(oos_cnt_only), "n_model_only_reversed": int(oos_mod_only),
                "count_reversals_residual_drop": {
                    "n": int(len(oos_cr)),
                    "w3_abs_resid_as_dist_mag": round(float(np.mean([x[2] for x in oos_cr])), 3) if oos_cr else None,
                    "w3_abs_resid_reversed_mag": round(float(np.mean([x[3] for x in oos_cr])), 3) if oos_cr else None,
                    "w4_abs_resid_as_dist_mag": round(float(np.mean([x[4] for x in oos_cr])), 3) if oos_cr else None,
                    "w4_abs_resid_reversed_mag": round(float(np.mean([x[5] for x in oos_cr])), 3) if oos_cr else None,
                },
                "count_agreement_controls": {
                    "n": int(len(oos_ca)),
                    "n_model_favors_reversal": int(oos_mod_only),
                    "control_note": "Pairs where V2.0 and quality WISE All-Sky count signs agree (|dN|>=4); 22 of 261 still favor the opposite association photometrically, so neither subset carries a fit-member truth label.",
                    "w3_abs_resid_as_dist_mag": round(float(np.mean([x[2] for x in oos_ca])), 3) if oos_ca else None,
                    "w3_abs_resid_reversed_mag": round(float(np.mean([x[3] for x in oos_ca])), 3) if oos_ca else None,
                    "w4_abs_resid_as_dist_mag": round(float(np.mean([x[4] for x in oos_ca])), 3) if oos_ca else None,
                    "w4_abs_resid_reversed_mag": round(float(np.mean([x[5] for x in oos_ca])), 3) if oos_ca else None,
                },
            },
        },
        "diagnostic_3_new_raw_wise_observable_on_vaatainen_1328": vaat_raw_res,
    }
    return summary, bim_pts, bim_ratios, num_bins_out + oos_bins, cand_rows_export, audit_1443_nums, vaat_raw_nums


def run_cross_section_audit(rows, tamper_flip_spins=False, tamper_shuffle_seed=None, tamper_zero_lag=False):
    """Reproduces the disjoint N=14,448 single-side scan/spin contrast (100 dE)."""
    by_num = {}
    for r in rows:
        by_num.setdefault(r["num"], []).append(r)

    singles = [by_num[num][0] for num in sorted(by_num.keys()) if len(by_num[num]) == 1]

    P_arr = np.array([e["P"] for e in singles], dtype=np.float64)
    if tamper_flip_spins:
        P_arr = -P_arr
    if tamper_shuffle_seed is not None:
        rng_t = np.random.default_rng(int(tamper_shuffle_seed))
        P_arr = np.abs(P_arr) * rng_t.permutation(np.sign(P_arr))

    if tamper_zero_lag:
        rng_zc = np.random.default_rng(20269999)
        E_arr = rng_zc.normal(0.0, 0.05, size=len(singles))
    else:
        E_arr = np.array([e["E"] for e in singles], dtype=np.float64)

    sd_arr = np.array([e["side"] for e in singles], dtype=np.float64)
    cnt_arr = np.array([e["n_frames"] for e in singles], dtype=np.int64)
    lat_arr = np.array([e["plat"] for e in singles], dtype=np.float64)
    H_arr = np.array([e["H"] for e in singles], dtype=np.float64)
    r_arr = np.array([e["r"] for e in singles], dtype=np.float64)
    ph_arr = np.array([e["ph"] for e in singles], dtype=np.float64)
    lon_arr = np.array([e["hlon"] for e in singles], dtype=np.float64)
    flg_arr = np.array([e["flags"] for e in singles], dtype=np.int64)
    tax_arr = np.array([e["tax"] for e in singles], dtype=np.int64)
    num_arr = np.array([e["num"] for e in singles], dtype=np.int64)

    K = (cnt_arr >= 4) & (lat_arr > 30.0) & (np.abs(P_arr) < 60.0) & np.isfinite(H_arr)

    def _eff_2x2(mask):
        v, vr, ns = [], [], []
        for s in (1.0, -1.0):
            for q in (1.0, -1.0):
                w = mask & (np.sign(P_arr) == s) & (sd_arr == q)
                if w.sum() < 5:
                    return {"n": int(mask.sum()), "est_pct": None, "se_pct": None, "z": None}
                v.append(float(E_arr[w].mean()))
                vr.append(float(E_arr[w].var(ddof=1) / w.sum()))
                ns.append(int(w.sum()))
        aft = 0.5 * (v[0] + v[3] - v[1] - v[2])
        se = 0.5 * math.sqrt(sum(vr))
        return {"n": int(mask.sum()), "cell_counts_pp_pm_rp_rm": ns,
                "est_pct": round(100.0 * aft, 4), "se_pct": round(100.0 * se, 4),
                "z": round(aft / se, 3) if se > 0.0 else 0.0}

    isS = np.isin(tax_arr, list(S_CODES))
    isC = np.isin(tax_arr, list(C_CODES))
    isX = np.isin(tax_arr, list(X_CODES))

    subgroups = {}
    for key, m in [
        ("full_single_side", K),
        ("flags_eq_0", K & (flg_arr == 0)),
        ("lon_overlap_150_270", K & (lon_arr >= 150.0) & (lon_arr < 270.0)),
        ("odd_numbers", K & (num_arr % 2 == 1)),
        ("even_numbers", K & (num_arr % 2 == 0)),
        ("empirical_high_pV_S_like", K & isS),
        ("empirical_low_pV_C_like", K & isC),
        ("empirical_mid_pV_X_like", K & isX),
        ("control_slow_gt_300h", (cnt_arr >= 4) & (lat_arr > 30.0) & (np.abs(P_arr) > 300.0) & np.isfinite(H_arr)),
        ("control_low_proj_lt_20deg", (cnt_arr >= 4) & (lat_arr < 20.0) & (np.abs(P_arr) < 60.0) & np.isfinite(H_arr)),
    ]:
        subgroups[key] = _eff_2x2(m)

    y = E_arr[K]; prog = np.sign(P_arr[K]); sd = sd_arr[K]; aft_x = prog * sd
    lon_r = np.radians(lon_arr[K])
    c1, s1, c2, s2 = np.cos(lon_r), np.sin(lon_r), np.cos(2.0 * lon_r), np.sin(2.0 * lon_r)
    X_base = np.column_stack([np.ones(K.sum()), aft_x, prog, sd, H_arr[K], np.log(r_arr[K]), ph_arr[K], np.log(np.abs(P_arr[K])), isS[K].astype(float), isC[K].astype(float)])
    X_lon = np.column_stack([X_base, c1, s1, c2, s2, prog * c1, prog * s1, prog * c2, prog * s2])
    bb, seb = hc1_ols(X_base, y)
    bl, sel = hc1_ols(X_lon, y)

    rng = np.random.default_rng(20261225)
    y_k = E_arr[K]; sd_k = sd_arr[K]; p_k = np.sign(P_arr[K])
    is_e = (sd_k == 1.0); is_w = (sd_k == -1.0)
    obs_a = 0.5 * (y_k[is_e & (p_k == 1)].mean() + y_k[is_w & (p_k == -1)].mean() - y_k[is_w & (p_k == 1)].mean() - y_k[is_e & (p_k == -1)].mean())
    nulls = np.empty(10000, dtype=np.float64)
    for it in range(10000):
        ps = rng.permutation(p_k)
        nulls[it] = 0.5 * (y_k[is_e & (ps == 1)].mean() + y_k[is_w & (ps == -1)].mean() - y_k[is_w & (ps == 1)].mean() - y_k[is_e & (ps == -1)].mean())
    nsd = float(nulls.std(ddof=1))
    exc = int(np.sum(np.abs(nulls) >= abs(obs_a)))

    return {
        "observable_note": "Disjoint single-side scan/spin contrast in 100*dE (relative bin-normalized S residual in %); separate objects share survey calibration and reference medians.",
        "n_primary_single_side": int(K.sum()),
        "subgroups_2x2": subgroups,
        "ols_covariates": {"est_pct": round(200.0 * float(bb[1]), 4), "se_pct": round(200.0 * float(seb[1]), 4), "z": round(float(bb[1] / seb[1]), 3)},
        "ols_plus_lon_harmonics_and_prog_x_lon": {"est_pct": round(200.0 * float(bl[1]), 4), "se_pct": round(200.0 * float(sel[1]), 4), "z": round(float(bl[1] / sel[1]), 3)},
        "permutation_null_10000": {
            "obs_pct": round(100.0 * float(obs_a), 4),
            "null_sd_pct": round(100.0 * nsd, 4),
            "max_abs_null_pct": round(100.0 * float(np.max(np.abs(nulls))), 4),
            "perm_ratio": round(float(obs_a / nsd), 3) if nsd > 0.0 else 0.0,
            "exceed_count": exc,
            "p_mc_plus_one_floor": round(float((exc + 1) / 10001.0), 6),
        },
    }


def run_gaia_dh_and_chawla_checks(data_dir, primary, slow_pairs):
    dh_path = os.path.join(data_dir, "gaia_dh_spin_agreement.csv")
    validate_csv_schema(dh_path, required_cols=INPUT_CSV_REQUIRED_COLS["gaia_dh_spin_agreement.csv"], min_rows=1)
    rows = []
    comp_nums = set()
    with open(dh_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            num = int(r["number_mp"])
            comp_nums.add(num)
            rows.append({
                "num": num, "P": float(r["gaia_spin_period"]),
                "lat": float(r["gaia_pole_lat"]), "flags": int(r["gaia_flags"]),
                "dh_prog": int(r["dh_prog"]),
            })
    out = {}
    for lbl, pred in [
        ("all_lat_gt_30_P_lt_60", lambda x: x["lat"] > 30.0 and abs(x["P"]) < 60.0),
        ("flags_eq_0_lat_gt_30_P_lt_60", lambda x: x["flags"] == 0 and x["lat"] > 30.0 and abs(x["P"]) < 60.0),
        ("flags_gt_0_lat_gt_30_P_lt_60", lambda x: x["flags"] > 0 and x["lat"] > 30.0 and abs(x["P"]) < 60.0),
        ("slow_rotators_P_gt_300h_lat_gt_30", lambda x: x["lat"] > 30.0 and abs(x["P"]) > 300.0),
        ("fast_rotators_P_lt_4h_lat_gt_30", lambda x: x["lat"] > 30.0 and abs(x["P"]) < 4.0),
    ]:
        sub = [x for x in rows if pred(x)]
        n = len(sub)
        ag = sum(1 for x in sub if (1 if x["P"] > 0 else -1) == x["dh_prog"])
        frac = ag / float(n) if n > 0 else float("nan")
        out[lbl] = {"n": n, "n_agree": ag, "agree_frac": round(frac, 4) if n > 0 else None,
                    "attenuation_1_minus_2f": round(2.0 * frac - 1.0, 4) if n > 0 else None}

    # Exact overlap of the 181 WISE slow pairs with frozen comparator & direct D&H check
    slow_nums = {x["num"] for x in slow_pairs}
    direct_slow_path = os.path.join(data_dir, "dh_direct_slow_pair_check.csv")
    validate_csv_schema(direct_slow_path, required_cols=INPUT_CSV_REQUIRED_COLS["dh_direct_slow_pair_check.csv"], min_rows=1)
    direct_slow = []
    with open(direct_slow_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            direct_slow.append({
                "num": int(r["number_mp"]),
                "sign_agree": int(r["sign_agree"]),
                "period_agree_1pct": int(r["period_agree_1pct"]),
            })
    pa_nums = {r["num"] for r in direct_slow if r["period_agree_1pct"] == 1}
    slow_pa = [x for x in slow_pairs if x["num"] in pa_nums]

    # Chawla+26 period reliability join
    chawla_path = os.path.join(data_dir, "chawla26_period_reliability.csv")
    validate_csv_schema(chawla_path, required_cols=INPUT_CSV_REQUIRED_COLS["chawla26_period_reliability.csv"], min_rows=1)
    chawla = {}
    with open(chawla_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            chawla[int(r["number_mp"])] = float(r["p_correct"])
    prim_ch = [x for x in primary if chawla.get(x["num"], -1.0) >= 0.8]
    slow_scores = [chawla[x["num"]] for x in slow_pairs if x["num"] in chawla]

    out["slow_pair_181_reliability_audit"] = {
        "n_slow_pairs": int(len(slow_pairs)),
        "n_in_frozen_comparator_of_719": int(len(slow_nums & comp_nums)),
        "direct_dh_matched": int(len(direct_slow)),
        "direct_dh_sign_agree": int(sum(r["sign_agree"] for r in direct_slow)),
        "direct_dh_period_agree_1pct": int(len(slow_pa)),
        "direct_dh_period_agree_1pct_dw3": pair_ols_stats(slow_pa, "dw3"),
        "direct_dh_period_agree_1pct_dlnS": pair_ols_stats(slow_pa, "dlnS"),
        "chawla26_n_scored": int(len(slow_scores)),
        "chawla26_median_p_correct": round(float(np.median(slow_scores)), 4) if slow_scores else None,
        "chawla26_n_ge_0p8": int(sum(1 for s in slow_scores if s >= 0.8)),
        "n_gaia_flags_eq_0": int(sum(1 for x in slow_pairs if x["flags"] == 0)),
    }
    out["chawla26_primary_p_ge_0p8"] = {
        "n": int(len(prim_ch)),
        "dw3": pair_ols_stats(prim_ch, "dw3"),
        "dw4": pair_ols_stats(prim_ch, "dw4"),
        "dlnS": pair_ols_stats(prim_ch, "dlnS"),
    }
    return out, prim_ch


def generate_figures(out_dir, results, nulls_w3, period_bins, obliq_bins, tpm_grid, bim_pts, bim_ratios):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.3,
        "axes.titlesize": 10.3,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.3,
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.9,
        "xtick.labelsize": 8.4,
        "ytick.labelsize": 8.4,
        "legend.fontsize": 7.9,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })

    fig_dir = os.path.join(out_dir, "figures")
    os.makedirs(fig_dir, exist_ok=True)
    C_BLUE = "#0072B2"
    C_ORANGE = "#D55E00"
    C_TEAL = "#009E73"
    C_GOLD = "#E69F00"

    # ---------------- FIGURE 1: 4-Band Spectrum + Residualized vs Fitted Permutation Null ----------------
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.0), dpi=300)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.14, wspace=0.26)

    ax = axes[0]
    fb = results["within_object_pairs"]["four_band_spectrum"]
    fb_c = results["within_object_pairs"]["four_band_common_subset"]
    lams = np.array([3.4, 4.6, 11.6, 22.1])
    ys_all = np.array([fb["W1"]["est"], fb["W2"]["est"], fb["W3"]["est"], fb["W4"]["est"]])
    es_all = np.array([fb["W1"]["se"], fb["W2"]["se"], fb["W3"]["se"], fb["W4"]["se"]])
    ys_com = np.array([fb_c["W1"]["est"], fb_c["W2"]["est"], fb_c["W3"]["est"], fb_c["W4"]["est"]])
    es_com = np.array([fb_c["W1"]["se"], fb_c["W2"]["se"], fb_c["W3"]["se"], fb_c["W4"]["se"]])

    ax.axhline(0.0, color="#666666", lw=1.0, ls="--", zorder=1)
    ax.axvspan(2.8, 4.0, color="#EEEEEE", alpha=0.85, zorder=0)
    ax.text(3.35, 0.056, "Reflected\nsunlight", ha="center", va="top", fontsize=7.9, color="#444444")
    ax.axvspan(8.5, 25.5, color="#FFF3E6", alpha=0.55, zorder=0)
    ax.text(16.2, 0.056, "Thermal-dominated bands", ha="center", va="top", fontsize=7.9, color="#8C3B00")

    ax.errorbar(lams * 0.955, ys_all, yerr=es_all, fmt="o", color=C_BLUE, lw=1.8, ms=6.2, capsize=3.5, zorder=3,
                label=f"All valid pairs (W1 N={fb['W1']['n']}, W2 N={fb['W2']['n']}, W3/W4 N={fb['W3']['n']})")
    ax.errorbar(lams * 1.045, ys_com, yerr=es_com, fmt="s--", color=C_ORANGE, lw=1.4, ms=5.4, capsize=3.0, zorder=3,
                label=f"Common 4-band subset (N={fb_c['W1']['n']}, offset +4.5%)")

    ann_bbox = dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#DDDDDD", lw=0.5, alpha=0.92)
    ax.annotate(f"W1: z = {fb['W1']['z']:+.2f}\n(control)", xy=(3.4 * 0.955, ys_all[0] + es_all[0] + 0.002),
                xytext=(4.95, 0.034), textcoords="data", ha="center", va="center", fontsize=7.9,
                fontweight="bold", color="#111111", bbox=ann_bbox,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.75, shrinkA=2, shrinkB=2))
    ax.annotate(f"W2: z = {fb['W2']['z']:+.1f}\n(mixed)", xy=(4.6 * 0.955, ys_all[1] - 0.002),
                xytext=(3.15, -0.094), textcoords="data", ha="center", va="center", fontsize=7.9,
                fontweight="bold", color="#111111", bbox=ann_bbox,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.75, shrinkA=2, shrinkB=4))
    ax.annotate(f"W3 (12 um):\nz = {fb['W3']['z']:.1f}", xy=(11.6 * 0.955, ys_all[2] + es_all[2] + 0.002),
                xytext=(11.2, -0.052), textcoords="data", ha="center", va="center", fontsize=7.9,
                fontweight="bold", color="#111111", bbox=ann_bbox,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.75, shrinkA=2, shrinkB=2))
    ax.annotate(f"W4 (22 um):\nz = {fb['W4']['z']:.1f}", xy=(22.1 * 0.955, ys_all[3] + es_all[3] + 0.002),
                xytext=(20.0, -0.032), textcoords="data", ha="center", va="center", fontsize=7.9,
                fontweight="bold", color="#111111", bbox=ann_bbox,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.75, shrinkA=2, shrinkB=2))

    ax.set_xscale("log")
    ax.set_xticks([3.4, 4.6, 11.6, 22.1])
    ax.set_xticklabels(["3.4\n(W1)", "4.6\n(W2)", "11.6\n(W3)", "22.1\n(W4)"])
    ax.set_xlim(2.50, 28.5)
    ax.set_ylim(-0.165, 0.064)
    ax.set_xlabel("WISE Wavelength (um; horizontal offset +/-4.5% for legibility)")
    ax.set_ylabel("Afternoon minus Morning Magnitude (mag)\n(Negative = Brighter Afternoon)")
    ax.set_title("(a) 4-Band Reflected-Light Control vs Thermal Contrast")
    ax.legend(loc="lower left", frameon=True, framealpha=0.96, fontsize=7.5)
    ax.grid(True, ls=":", alpha=0.4)

    ax = axes[1]
    p_w3 = results["within_object_pairs"]["permutations_10000"]["dw3"]
    prim = results["within_object_pairs"]["primary_N1613"]
    pr_s = results["within_object_pairs"]["prograde_vs_retrograde"]["dw3"]
    st_w3 = results["within_object_pairs"]["time_stratified_permutations_192"]["outcomes"]["dw3"]
    ax.hist(nulls_w3, bins=45, density=True, color="#B0C4DE", edgecolor=C_BLUE, lw=0.6, alpha=0.85,
            label=f"10,000 spin-sign shuffles\n(null SD = {p_w3['null_sd_projection']:.4f} mag)")
    ax.axvline(p_w3["obs_residualized_projection"], color=C_ORANGE, lw=2.4, ls="-",
               label=(f"Residualized projection = {p_w3['obs_residualized_projection']:+.4f} mag\n"
                      f"(ratio = {p_w3['perm_ratio_projection']:.1f}, 0/10,000, p_MC >= 1/10,001)"))
    ins_txt = (
        f"HC1 Partial Regression (W3, N={prim['n_primary']}):\n"
        f"  Combined:   {prim['dw3']['est']:+.4f} +/- {prim['dw3']['se']:.4f} mag (z = {prim['dw3']['z']:.1f})\n"
        f"  Prograde (N={pr_s['prograde']['n']}):   {pr_s['prograde']['est']:+.4f} +/- {pr_s['prograde']['se']:.4f} (z = {pr_s['prograde']['z']:.1f})\n"
        f"  Retrograde (N={pr_s['retrograde']['n']}): {pr_s['retrograde']['est']:+.4f} +/- {pr_s['retrograde']['se']:.4f} (z = {pr_s['retrograde']['z']:.1f})\n"
        f"  100 dln S (T_col*r^0.5): +{100*prim['dlnS']['est']:.2f} +/- {100*prim['dlnS']['se']:.2f}% (z = +{prim['dlnS']['z']:.1f})\n"
        f"  192-stratum shuffles: {st_w3['exceed_count']}/10,000 (null mean {st_w3['restricted_null_mean']:+.4f})"
    )
    ax.text(0.16, 0.97, ins_txt, transform=ax.transAxes, va="top", ha="left", fontsize=7.2,
            bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8FAFC", edgecolor="#999999", lw=0.8))
    ax.set_xlim(-0.114, 0.028)
    ax.set_xlabel("Residualized Projection W3 Statistic (mag)")
    ax.set_ylabel("Probability Density")
    ax.set_title("(b) 10,000 Spin-Sign Shuffles vs Partial Regression (W3)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.15, 0.56), frameon=True, framealpha=0.96, fontsize=7.4)
    ax.grid(True, ls=":", alpha=0.4)

    fig.suptitle("Within-Object Asteroid Diurnal Thermal Contrast (WISE All-Sky x Gaia DR4)", fontsize=11.4, fontweight="bold")
    fig.savefig(os.path.join(fig_dir, "fig1_within_object_multiband_and_nulls.png"), dpi=300, metadata={"Software": "matplotlib"})
    plt.close(fig)

    # ---------------- FIGURE 2: Period Trend + Periodic Fourier Diagnostic TPM & Pole-Latitude Trend ----------------
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.0), dpi=300)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.14, wspace=0.27)

    ax = axes[0]
    Ps = np.array([b["P_med_h"] for b in period_bins])
    w3_obs = np.array([b["dw3"]["est"] for b in period_bins])
    w3_err = np.array([b["dw3"]["se"] for b in period_bins])
    w4_obs = np.array([b["dw4"]["est"] for b in period_bins])
    w4_err = np.array([b["dw4"]["se"] for b in period_bins])
    th_g = np.array([g["Theta"] for g in tpm_grid])
    w3_g = np.array([g["dW3"] for g in tpm_grid])
    w4_g = np.array([g["dW4"] for g in tpm_grid])
    P_dense = np.geomspace(2.2, 650.0, 200)
    tpm_f = results["tpm_and_yarkovsky_illustrative_diagnostic"]["fit_exact_phase_20deg_240x48"]
    gam_cov = tpm_f["gamma_flux_cov2x2_SI"]
    Tss_r = results["tpm_and_yarkovsky_illustrative_diagnostic"]["Tss_ref_K"]
    att = results["tpm_and_yarkovsky_illustrative_diagnostic"]["attenuation_factor_empirical"]
    Th_d = gam_cov * np.sqrt(2.0 * math.pi / (P_dense * 3600.0)) / (EPS_EMISS * SIGMA_SB * (Tss_r ** 3))
    pw3_d = att * np.interp(Th_d, th_g, w3_g)
    pw4_d = att * np.interp(Th_d, th_g, w4_g)

    ax.axhline(0.0, color="#666666", lw=0.9, ls="--", zorder=1)
    ax.plot(P_dense, pw3_d, "-", color=C_BLUE, lw=1.7, alpha=0.82, zorder=2,
            label=f"Illustrative Fourier TPM W3 (Gamma={gam_cov:.1f} SI, 2x2 cov)")
    ax.plot(P_dense, pw4_d, "--", color=C_ORANGE, lw=1.7, alpha=0.82, zorder=2,
            label=f"Illustrative Fourier TPM W4 (chi2={tpm_f['chi2_flux_cov2x2_13dof']:.1f}/13)")
    ax.errorbar(Ps * 0.94, w3_obs, yerr=w3_err, fmt="o", color=C_BLUE, ms=5.6, capsize=3.0, zorder=3,
                label="Observed W3 (12 um, abscissa -6%)")
    ax.errorbar(Ps * 1.06, w4_obs, yerr=w4_err, fmt="s", color=C_ORANGE, ms=5.1, capsize=3.0, zorder=3,
                label="Observed W4 (22 um, abscissa +6%)")

    slow_b = period_bins[-1]
    slow_comp = results["gaia_vs_dh_spin_fidelity"]["slow_rotators_P_gt_300h_lat_gt_30"]
    slow_aud = results["gaia_vs_dh_spin_fidelity"]["slow_pair_181_reliability_audit"]
    # Place slow-rotator box and leader strictly BELOW y=0 and curves, ABOVE the legend (zero crossing of y=0!)
    ax.annotate(
        f"Slow endpoint (>300 h, N={slow_b['n']}):\n"
        f"W3 z={slow_b['dw3']['z']:.1f}, 100 dln S z={slow_b['dlnS']['z']:+.1f}\n"
        f"D&H ext: {slow_comp['n_agree']}/{slow_comp['n']} ({100*slow_comp['agree_frac']:.1f}%); "
        f"{slow_aud['n_in_frozen_comparator_of_719']}/181 in sample",
        xy=(Ps[-1] * 0.94, w3_obs[-1] - w3_err[-1] - 0.002),
        xytext=(155.0, -0.088), textcoords="data", ha="center", va="center", fontsize=6.9,
        arrowprops=dict(arrowstyle="->", color="#444444", lw=0.85),
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#F8FAFC", edgecolor="#888888", lw=0.75))
    ax.set_xscale("log")
    ax.set_xlim(2.2, 820.0)
    ax.set_ylim(-0.165, 0.052)
    ax.set_xlabel("Rotation Period |P| (hours; W3/W4 displaced +/-6% for visibility)")
    ax.set_ylabel("Afternoon minus Morning Magnitude (mag)")
    ax.set_title("(a) Spin-Period Trend & Illustrative Periodic TPM (N = 2,183)")
    ax.legend(loc="lower right", frameon=True, framealpha=0.96, fontsize=7.2)
    ax.grid(True, ls=":", alpha=0.4)

    ax = axes[1]
    lats_m = np.array([b["lat_mid_deg"] for b in obliq_bins])
    ow3 = np.array([b["dw3"]["est"] for b in obliq_bins])
    ew3 = np.array([b["dw3"]["se"] for b in obliq_bins])
    ow4 = np.array([b["dw4"]["est"] for b in obliq_bins])
    ew4 = np.array([b["dw4"]["se"] for b in obliq_bins])
    sb_diag = results["within_object_pairs"]["obliquity_sin_beta_rejection_test"]
    s_grid = np.linspace(0.0, 90.0, 180)
    a3 = sb_diag["W3"]["amp_mag"]
    a4 = sb_diag["W4"]["amp_mag"]

    ax.axhline(0.0, color="#666666", lw=0.9, ls="--", zorder=1)
    ax.plot(s_grid, a3 * np.sin(np.radians(s_grid)), "-", color=C_BLUE, lw=1.4, alpha=0.55, zorder=2,
            label=f"Ref A sin|beta| W3 (rejected: chi2={sb_diag['W3']['chi2_4dof']:.1f}/4, p={sb_diag['W3']['p_value']:.1e})")
    ax.plot(s_grid, a4 * np.sin(np.radians(s_grid)), "--", color=C_ORANGE, lw=1.4, alpha=0.55, zorder=2,
            label=f"Ref A sin|beta| W4 (rejected: chi2={sb_diag['W4']['chi2_4dof']:.1f}/4, p={sb_diag['W4']['p_value']:.1e})")
    ax.errorbar(lats_m - 1.2, ow3, yerr=ew3, fmt="o", color=C_BLUE, ms=5.8, capsize=3.0, zorder=3,
                label="Observed W3 (12 um, abscissa -1.2 deg)")
    ax.errorbar(lats_m + 1.2, ow4, yerr=ew4, fmt="s", color=C_ORANGE, ms=5.3, capsize=3.0, zorder=3,
                label="Observed W4 (22 um, abscissa +1.2 deg)")
    ob0 = obliq_bins[0]
    lp_con = results["within_object_pairs"]["low_projection_control_diagnostics"]
    # Keep annotation box strictly ABOVE y=0 dashed line in empty white headroom (symmetric with panel a)
    ax.annotate(
        f"Low-projection control (0-20 deg, N={ob0['n']}; {lp_con['n_full_geom_consistent']} geom-consistent):\n"
        f"W3 = {ob0['dw3']['est']:+.4f} +/- {ob0['dw3']['se']:.4f} (z={ob0['dw3']['z']:+.2f}); "
        f"W4 = {ob0['dw4']['est']:+.4f} +/- {ob0['dw4']['se']:.4f} (z={ob0['dw4']['z']:+.2f})",
        xy=(lats_m[0] + 1.2, ow4[0] + ew4[0] + 0.002),
        xytext=(53.0, 0.015), textcoords="data", ha="center", va="bottom", fontsize=6.8,
        arrowprops=dict(arrowstyle="->", color="#444444", lw=0.85),
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#F8FAFC", edgecolor="#888888", lw=0.75))
    ax.set_xlim(0.0, 92.0)
    ax.set_ylim(-0.165, 0.052)
    ax.set_xlabel("Spin-Pole Ecliptic Latitude |beta| (deg; displaced +/-1.2 deg)")
    ax.set_ylabel("Afternoon minus Morning Magnitude (mag)")
    ax.set_title("(b) Strengthens with |beta|; Exact sin|beta| Rejected")
    ax.legend(loc="lower left", frameon=True, framealpha=0.96, fontsize=6.9)
    ax.grid(True, ls=":", alpha=0.4)

    fig.suptitle("Period Trend, Illustrative Periodic Smooth-Sphere TPM, and Pole-Latitude Geometry", fontsize=11.4, fontweight="bold")
    fig.savefig(os.path.join(fig_dir, "fig2_period_obliquity_tpm_scaling.png"), dpi=300, metadata={"Software": "matplotlib"})
    plt.close(fig)

    # ---------------- FIGURE 3: Separated NEOWISE V2.0 Archive Forensics ----------------
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.1), dpi=300)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.14, wspace=0.28)

    ax = axes[0]
    ox_p = np.array([x["obs_res3"] for x in bim_pts])
    my_p = np.array([x["mas_res3"] for x in bim_pts])
    pos_m = bim_ratios > 0.25
    neg_m = bim_ratios < -0.25
    oth_m = (~pos_m) & (~neg_m)
    m2a = results["neowise_v2_archive_forensics"]["diagnostic_2a_masiero2011_reconstruction"]
    # Draw diagonal reference guides over [-0.76, 0.76] and place compact legend strictly in upper-left (x < 0) clear of x = 0 guide!
    glim = 0.76
    ax.plot([-glim, glim], [-glim, glim], "-", color=C_BLUE, lw=1.2, alpha=0.55,
            label=(f"Ref y=+x (cand. retained, N={int(pos_m.sum())})\n"
                   f"  r={m2a['positive_branch_gt_0p25']['pearson_r']:+.3f}, slope={m2a['positive_branch_gt_0p25']['slope']:+.2f}"))
    ax.plot([-glim, glim], [glim, -glim], "--", color=C_ORANGE, lw=1.2, alpha=0.65,
            label=(f"Ref y=-x (cand. reversed, N={int(neg_m.sum())})\n"
                   f"  r={m2a['negative_branch_lt_m0p25']['pearson_r']:+.3f}, slope={m2a['negative_branch_lt_m0p25']['slope']:+.2f}"))
    ax.scatter(ox_p[pos_m], my_p[pos_m], s=10, color=C_BLUE, alpha=0.48, edgecolors="none")
    ax.scatter(ox_p[neg_m], my_p[neg_m], s=13, color=C_ORANGE, marker="^", alpha=0.58, edgecolors="none")
    if oth_m.sum() > 0:
        ax.scatter(ox_p[oth_m], my_p[oth_m], s=11, color="#777777", alpha=0.65,
                   label=f"Intermediate (N={int(oth_m.sum())}; {m2a['n_valley_abs_le_0p10']} |y/x|<=0.10)")
    ax.axhline(0.0, color="#999999", lw=0.6)
    ax.axvline(0.0, color="#999999", lw=0.6)
    ax.set_xlim(-0.90, 0.90)
    ax.set_ylim(-0.85, 1.32)
    ax.set_xlabel("Observed WISE All-Sky Residual dW3 (E - L, mag)")
    ax.set_ylabel("Masiero+2011 Reconstruction Residual dW3 (mag)")
    ax.set_title("(a) Masiero+2011 Forward Residual Candidates (N = %d)" % len(bim_pts))
    ax.legend(loc="upper left", frameon=True, framealpha=0.96, fontsize=6.4)
    ax.grid(True, ls=":", alpha=0.4)

    ax = axes[1]
    d1 = results["neowise_v2_archive_forensics"]["diagnostic_1_conditional_count_discordance"]
    d2a = m2a["model_separated_gt_0p15"]
    d2b = results["neowise_v2_archive_forensics"]["diagnostic_2b_actual_irsa_v2_parameters"]
    d2c = results["neowise_v2_archive_forensics"]["diagnostic_2c_irsa_v2_out_of_sample_non_vaatainen"]
    d3 = results["neowise_v2_archive_forensics"]["diagnostic_3_new_raw_wise_observable_on_vaatainen_1328"]

    nb = d1["by_asteroid_number"]
    xs = np.arange(len(nb))
    fracs = [100.0 * b["opposite_frac"] for b in nb]
    yerr_lo = [100.0 * (b["opposite_frac"] - b["wilson_95_lo"]) for b in nb]
    yerr_hi = [100.0 * (b["wilson_95_hi"] - b["opposite_frac"]) for b in nb]
    ax.bar(xs, fracs, yerr=[yerr_lo, yerr_hi], width=0.54, color=[C_BLUE, C_TEAL, C_GOLD, C_ORANGE],
           edgecolor="#222222", lw=0.8, capsize=4.0, alpha=0.88)
    for xi, fr, ehi, b in zip(xs, fracs, yerr_hi, nb):
        ax.text(xi, fr + ehi + 1.8, f"{fr:.1f}%\n({b['n_opposite']}/{b['n']})", ha="center", va="bottom", fontsize=7.7, fontweight="bold")
    ax.set_xticks(xs)
    ax.set_xticklabels([b["bin"] for b in nb])
    ax.set_ylim(0.0, 128.0)
    ax.set_xlabel("Asteroid Number Bin (Conditional Selection: |dN| >= 4, N = 330)")
    ax.set_ylabel("Conditional Count Discordance (%) with Wilson 95% CI")
    ax.set_title("(b) Conditional Count Discordance & Separated Archive Tests")

    box_txt = (
        f"1) Count discordance (|dN|>=4): {d1['n_opposite_sign']}/{d1['n_selected_abs_dN_ge4']} = {100*d1['opposite_sign_frac']:.1f}% (Wilson {100*d1['wilson_95_ci'][0]:.1f}-{100*d1['wilson_95_ci'][1]:.1f}%)\n"
        f"   OOS IRSA V2 non-Vaatainen: {d2c['w3_count_discordance_ge4']['n_opposite']}/{d2c['w3_count_discordance_ge4']['n']} W3 ({100*d2c['w3_count_discordance_ge4']['opposite_frac']:.1f}%), {d2c['forward_model_control_and_agreement']['n_agree']}/{d2c['forward_model_control_and_agreement']['n_pass_both_count_and_model']} count-model agree\n"
        f"2) Actual IRSA V2 eta (same outcome): all 1,435 z={d2b['policy_all_1435_reverse_391_v2_separated']['original']['z']:.2f} -> {d2b['policy_all_1435_reverse_391_v2_separated']['reassigned']['z']:.2f}\n"
        f"   980 V2-sep z={d2b['policy_v2_model_separated_980_reverse_391']['original']['z']:.2f} -> {d2b['policy_v2_model_separated_980_reverse_391']['reassigned']['z']:.2f} | Mas11 spin-blind assign (447): {d2a['as_distributed_preferred']['z']:+.2f}/{d2a['reversal_preferred']['z']:+.2f}\n"
        f"3) New raw WISE observable (N={d3['n_pairs']}): W3 z={d3['dw3']['z']:.1f}, 100 dln S z={d3['dlnS']['z']:+.1f}\n"
        f"4) Quarantine ambiguous dates; reject bulk swaps"
    )
    ax.text(0.02, 0.98, box_txt, transform=ax.transAxes, va="top", ha="left", fontsize=6.4,
            bbox=dict(boxstyle="round,pad=0.30", facecolor="#FFFDF5", edgecolor="#999999", lw=0.8))
    ax.grid(True, axis="y", ls=":", alpha=0.4)

    fig.suptitle("NASA/IPAC NEOWISE V2.0 Epoch-Association Forensics (Four Separated Diagnostics)", fontsize=11.4, fontweight="bold")
    fig.savefig(os.path.join(fig_dir, "fig3_neowise_v2_epoch_swap_bug.png"), dpi=300, metadata={"Software": "matplotlib"})
    plt.close(fig)

    # ---------------- FIGURE 4: Confounder Matrix + Disjoint Single-Side Scan/Spin Contrast ----------------
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 6.8), dpi=300)
    fig.subplots_adjust(left=0.22, right=0.975, top=0.88, bottom=0.10, wspace=0.70)

    cb = results["within_object_pairs"]["confounder_battery"]
    fl0 = results["gaia_vs_dh_spin_fidelity"]["flags_eq_0_lat_gt_30_P_lt_60"]
    pair_items = [
        ("Primary paired (|lat|>30, |P|<60)", cb["primary"]),
        (f"Gaia flags == 0 ({fl0['n_agree']}/{fl0['n']} = {100*fl0['agree_frac']:.1f}%)", cb["flags_eq_0"]),
        ("Chawla+26 p_correct >= 0.8", cb["chawla_p_ge_0p8"]),
        ("Disjoint excl. swap audit", cb["exclude_swap_audit"]),
        ("Ultra-high SNR (e3<.03, e4<.06)", cb["ultra_high_snr"]),
        ("High Gal. lat |b| > 20 deg", cb["gal_b_gt_20"]),
        ("Low confusion (mconf < 0.30)", cb["mconf_lt_0p30"]),
        ("High cadence (n >= 8 / side)", cb["cnt_ge_8"]),
        ("Odd asteroid numbers", cb["odd_numbers"]),
        ("Even asteroid numbers", cb["even_numbers"]),
        ("Empirical high-pV (S-like)", cb["empirical_high_pV_S_like"]),
        ("Empirical low-pV (C-like)", cb["empirical_low_pV_C_like"]),
        ("Empirical mid-pV (X-like)", cb["empirical_mid_pV_X_like"]),
        ("Small / faint (H >= 13.0)", cb["H_ge_13"]),
        ("Large / bright (H < 11.8)", cb["H_lt_11p8"]),
        ("Mean r < 2.65 AU", cb["r_lt_2p65"]),
        ("Mean r >= 3.05 AU", cb["r_ge_3p05"]),
        ("Control: Slow |P| > 300 h", cb["control_slow_gt_300h"]),
        ("Control: Low-proj |lat| < 20 deg", cb["control_low_proj_lt_20deg"]),
    ]

    ax = axes[0]
    y_pos = np.arange(len(pair_items))[::-1]
    ax.axvline(0.0, color="#666666", lw=1.0, ls="--")
    ax.axvline(cb["primary"]["dw3"]["est"], color=C_BLUE, lw=1.1, ls=":", alpha=0.7)
    for yp, (lbl, item) in zip(y_pos, pair_items):
        is_ctrl = lbl.startswith("Control:")
        col = C_ORANGE if is_ctrl else C_BLUE
        mk = "D" if is_ctrl else "o"
        est = item["dw3"]["est"]
        se = item["dw3"]["se"]
        zv = item["dw3"]["z"]
        z_str = f"{zv:+.2f}" if abs(zv) < 0.1 else f"{zv:+.1f}"
        ax.errorbar(est, yp, xerr=se, fmt=mk, color=col, ms=4.8, capsize=2.5, lw=1.25)
        ax.text(0.022, yp, f"z={z_str} (N={item['dw3']['n']})", va="center", ha="left", fontsize=7.2, color=col)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([x[0] for x in pair_items], fontsize=7.9)
    ax.set_xlim(-0.158, 0.125)
    ax.set_xlabel("Afternoon minus Morning W3 Magnitude (mag)")
    ax.set_title("(a) Within-Object Paired Subgroup & Control Matrix (W3)")
    ax.grid(True, axis="x", ls=":", alpha=0.4)

    ax = axes[1]
    cs = results["cross_section_single_side"]
    cs_s = cs["subgroups_2x2"]
    cs_items = [
        ("Full single-side 2x2 contrast", cs_s["full_single_side"]),
        ("OLS w/ covariates (H,r,ph,P,tax)", {"n": cs["n_primary_single_side"], "est_pct": cs["ols_covariates"]["est_pct"], "se_pct": cs["ols_covariates"]["se_pct"], "z": cs["ols_covariates"]["z"]}),
        ("OLS + lon harmonics + spin*lon", {"n": cs["n_primary_single_side"], "est_pct": cs["ols_plus_lon_harmonics_and_prog_x_lon"]["est_pct"], "se_pct": cs["ols_plus_lon_harmonics_and_prog_x_lon"]["se_pct"], "z": cs["ols_plus_lon_harmonics_and_prog_x_lon"]["z"]}),
        ("Gaia flags == 0 only", cs_s["flags_eq_0"]),
        ("Lon overlap 150-270 deg", cs_s["lon_overlap_150_270"]),
        ("Odd asteroid numbers", cs_s["odd_numbers"]),
        ("Even asteroid numbers", cs_s["even_numbers"]),
        ("Empirical high-pV (S-like)", cs_s["empirical_high_pV_S_like"]),
        ("Empirical low-pV (C-like)", cs_s["empirical_low_pV_C_like"]),
        ("Empirical mid-pV (X-like)", cs_s["empirical_mid_pV_X_like"]),
        ("Control: Slow |P| > 300 h", cs_s["control_slow_gt_300h"]),
        ("Control: Low-proj |lat| < 20 deg", cs_s["control_low_proj_lt_20deg"]),
    ]
    y2 = np.arange(len(cs_items))[::-1]
    ax.axvline(0.0, color="#666666", lw=1.0, ls="--")
    ax.axvline(cs_s["full_single_side"]["est_pct"], color=C_TEAL, lw=1.1, ls=":", alpha=0.7)
    for yp, (lbl, item) in zip(y2, cs_items):
        is_ctrl = lbl.startswith("Control:")
        col = C_ORANGE if is_ctrl else C_TEAL
        mk = "D" if is_ctrl else "s"
        zv = item["z"]
        z_str = f"{zv:+.2f}" if abs(zv) < 0.1 else f"{zv:+.1f}"
        ax.errorbar(item["est_pct"], yp, xerr=item["se_pct"], fmt=mk, color=col, ms=5.0, capsize=2.8, lw=1.3)
        ax.text(1.28, yp, f"z={z_str} (N={item['n']})", va="center", ha="left", fontsize=7.3, color=col)
    ax.set_yticks(y2)
    ax.set_yticklabels([x[0] for x in cs_items], fontsize=8.0)
    ax.set_xlim(-0.55, 2.38)
    ax.set_xlabel("Scan/Spin Contrast: 100 dE (Relative Bin-Normalized S Residual, %)")
    ax.set_title("(b) Single-Side Scan/Spin Contrast (N = 14,448)")
    ax.grid(True, axis="x", ls=":", alpha=0.4)

    fig.suptitle("Subgroup Stability, Empirical Taxonomic Groupings, and Control Matrix", fontsize=11.4, fontweight="bold")
    fig.savefig(os.path.join(fig_dir, "fig4_population_cross_section_and_confounders.png"), dpi=300, metadata={"Software": "matplotlib"})
    plt.close(fig)


def run_pipeline(data_dir, out_dir, skip_figures=False, tamper_flip_spins=False, tamper_shuffle_seed=None, tamper_zero_lag=False, tamper_unswap_neowise=False):
    # Strictly validate all input CSV schemas AND canonical signed-integer 1-to-1 Gaia source_id bijections BEFORE any science computation!
    validate_input_bijections(data_dir)
    os.makedirs(os.path.join(out_dir, "outputs"), exist_ok=True)
    off_doc = json.load(open(os.path.join(data_dir, "wise_color_offset.json"), encoding="utf-8"))
    w34_off = float(off_doc["w3_minus_w4_offset_mag"])

    rows = load_epoch_aggregates(data_dir)
    all_pairs = build_within_object_pairs(
        rows, w34_off,
        tamper_flip_spins=tamper_flip_spins,
        tamper_shuffle_seed=tamper_shuffle_seed,
        tamper_zero_lag=tamper_zero_lag,
    )

    primary = [x for x in all_pairs if x["plat"] > 30.0 and x["absP"] < 60.0]
    w1_sub = [x for x in primary if x["ok_w1"]]
    w2_sub = [x for x in primary if x["ok_w2"]]
    common_4b = [x for x in primary if x["ok_w1"] and x["ok_w2"]]
    slow_pairs = [x for x in all_pairs if x["plat"] > 30.0 and x["absP"] > 300.0]
    low_proj = [x for x in all_pairs if x["plat"] < 20.0 and x["absP"] < 60.0]
    low_proj_consistent = [x for x in low_proj if x["geom_consistent"]]

    # Archive forensics (returns overlap sets so we compute disjoint N=814 primary check!)
    neowise_res, bim_pts, bim_ratios, swap_csv_rows, cand_rows_export, audit_1443_nums, vaat_1328_nums = run_neowise_v2_archive_forensics(
        data_dir, tamper_unswap_neowise=tamper_unswap_neowise
    )
    prim_nums = {x["num"] for x in primary}
    excl_swap_audit = [x for x in primary if x["num"] not in audit_1443_nums]

    # Gaia vs D&H and Chawla+26 checks
    fidelity_res, prim_chawla = run_gaia_dh_and_chawla_checks(data_dir, primary, slow_pairs)

    prim_stats = {
        "n_pairs_all_gaia_opposite_side": int(len(all_pairs)),
        "n_primary": int(len(primary)),
        "overlap_with_vaatainen_1328_raw_wise": int(len(prim_nums & vaat_1328_nums)),
        "overlap_with_swap_audit_1443": int(len(prim_nums & audit_1443_nums)),
        "disjoint_exclude_swap_audit_n": int(len(excl_swap_audit)),
        "disjoint_exclude_swap_audit_4band_counts": {
            "n_w1_valid": int(sum(1 for x in excl_swap_audit if x["ok_w1"])),
            "n_w2_valid": int(sum(1 for x in excl_swap_audit if x["ok_w2"])),
            "n_common_4band_intersection": int(sum(1 for x in excl_swap_audit if x["ok_w1"] and x["ok_w2"])),
        },
        "mean_w3d_abs": round(float(np.mean([x["w3d_abs"] for x in primary])), 4),
        "dw3": pair_ols_stats(primary, "dw3"),
        "dw4": pair_ols_stats(primary, "dw4"),
        "dw34": pair_ols_stats(primary, "dw34"),
        "dlnS": pair_ols_stats(primary, "dlnS"),
        "dlnS_recomp_from_epoch_w34": pair_ols_stats(primary, "dlnS_recomp"),
        "dlnS_zero_offset_epoch_sensitivity": pair_ols_stats(primary, "dlnS_off0"),
        "dE": pair_ols_stats(primary, "dE"),
        "all_usable_2445_dw3": pair_ols_stats(all_pairs, "dw3"),
        "all_usable_2445_dw4": pair_ols_stats(all_pairs, "dw4"),
        "all_usable_2445_dlnS": pair_ols_stats(all_pairs, "dlnS"),
        "spin_interacted_nuisance_dw3": pair_ols_spin_interacted(primary, "dw3"),
        "alternate_pole_sensitivity": {
            "n_primary_with_pole2": int(sum(1 for x in primary if x["has_alt_pole"])),
            "dw3": pair_ols_stats(primary, "dw3", use_alt_pole=True),
            "dw4": pair_ols_stats(primary, "dw4", use_alt_pole=True),
            "dlnS": pair_ols_stats(primary, "dlnS", use_alt_pole=True),
        },
        "w1_subset_224_dw3": pair_ols_stats(w1_sub, "dw3"),
    }

    four_band = {
        "W1": pair_ols_stats(w1_sub, "dw1"),
        "W2": pair_ols_stats(w2_sub, "dw2"),
        "W3": pair_ols_stats(primary, "dw3"),
        "W4": pair_ols_stats(primary, "dw4"),
    }
    four_band_common = {
        "W1": pair_ols_stats(common_4b, "dw1"),
        "W2": pair_ols_stats(common_4b, "dw2"),
        "W3": pair_ols_stats(common_4b, "dw3"),
        "W4": pair_ols_stats(common_4b, "dw4"),
        "W3_minus_W4": pair_ols_stats(common_4b, "dw34"),
        "dlnS": pair_ols_stats(common_4b, "dlnS"),
        "dlnS_recomp": pair_ols_stats(common_4b, "dlnS_recomp"),
        "dE": pair_ols_stats(common_4b, "dE"),
    }
    pr_split = {
        "dw3": pair_prog_retr_split(primary, "dw3"),
        "dw4": pair_prog_retr_split(primary, "dw4"),
        "dlnS": pair_prog_retr_split(primary, "dlnS"),
    }

    # Global 10,000 permutations (projection + partial regression) + 192-stratum time-stratified permutations
    perm_w3, nulls_w3 = run_pair_permutations(primary, "dw3", n_perm=10000, seed=20261225)
    perm_w4, _ = run_pair_permutations(primary, "dw4", n_perm=10000, seed=20261226)
    perm_dlnS, _ = run_pair_permutations(primary, "dlnS", n_perm=10000, seed=20261227)
    perm_w1, _ = run_pair_permutations(w1_sub, "dw1", n_perm=10000, seed=20261228)
    perm_strat = run_time_stratified_permutations(primary, ("dw3", "dw4", "dlnS"), n_perm=10000, seed=8617)

    # Complete paired confounder & control battery
    conf_defs = [
        ("primary", primary),
        ("flags_eq_0", [x for x in primary if x["flags"] == 0]),
        ("chawla_p_ge_0p8", prim_chawla),
        ("exclude_swap_audit", excl_swap_audit),
        ("ultra_high_snr", [x for x in primary if x["e3_max"] < 0.03 and x["e4_max"] < 0.06]),
        ("w3_gt6_w4_gt3", [x for x in primary if x["w3_min"] > 6.0 and x["w4_min"] > 3.0]),
        ("ecc_lt_0p10", [x for x in primary if math.isfinite(x["ecc_mean"]) and x["ecc_mean"] < 0.10]),
        ("visit_span_le_2d", [x for x in primary if x["span_max_d"] <= 2.0]),
        ("gal_b_gt_20", [x for x in primary if x["gal_b_min"] > 20.0]),
        ("mconf_lt_0p30", [x for x in primary if x["mconf_max"] < 0.30]),
        ("cnt_ge_8", [x for x in primary if x["n_min"] >= 8]),
        ("odd_numbers", [x for x in primary if x["num"] % 2 == 1]),
        ("even_numbers", [x for x in primary if x["num"] % 2 == 0]),
        ("empirical_high_pV_S_like", [x for x in primary if x["tax"] in S_CODES]),
        ("empirical_low_pV_C_like", [x for x in primary if x["tax"] in C_CODES]),
        ("empirical_mid_pV_X_like", [x for x in primary if x["tax"] in X_CODES]),
        ("H_lt_11p8", [x for x in primary if math.isfinite(x["H_mean"]) and x["H_mean"] < 11.8]),
        ("H_11p8_13", [x for x in primary if math.isfinite(x["H_mean"]) and 11.8 <= x["H_mean"] < 13.0]),
        ("H_ge_13", [x for x in primary if math.isfinite(x["H_mean"]) and x["H_mean"] >= 13.0]),
        ("r_lt_2p65", [x for x in primary if x["r_mean"] < 2.65]),
        ("r_2p65_3p05", [x for x in primary if 2.65 <= x["r_mean"] < 3.05]),
        ("r_ge_3p05", [x for x in primary if x["r_mean"] >= 3.05]),
        ("control_slow_gt_300h", slow_pairs),
        ("control_low_proj_lt_20deg", low_proj),
        ("control_low_proj_geom_consistent", low_proj_consistent),
    ]
    conf_battery = {}
    for nm, sub in conf_defs:
        conf_battery[nm] = {
            "n": int(len(sub)),
            "dw3": pair_ols_stats(sub, "dw3"),
            "dw4": pair_ols_stats(sub, "dw4"),
            "dlnS": pair_ols_stats(sub, "dlnS"),
        }

    # 7-bin spin-period scaling WITH within-bin 2x2 W3/W4 HC1 influence covariance
    p_edges = [(0.0, 4.0), (4.0, 6.0), (6.0, 10.0), (10.0, 20.0), (20.0, 60.0), (60.0, 300.0), (300.0, 1e6)]
    period_bins = []
    for lo, hi in p_edges:
        sub = [x for x in all_pairs if x["plat"] > 30.0 and lo <= x["absP"] < hi]
        pmed = float(np.median([x["absP"] for x in sub])) if sub else float("nan")
        n_b = len(sub)
        X_b = np.column_stack([
            np.ones(n_b),
            [x["sgn"] for x in sub], [x["dlnr"] for x in sub],
            [x["dph"] for x in sub], [x["dasb_obs"] for x in sub], [x["dasb_sun"] for x in sub],
        ])
        y3_b = np.array([x["dw3"] for x in sub], dtype=np.float64)
        y4_b = np.array([x["dw4"] for x in sub], dtype=np.float64)
        cov34, corr34 = hc1_cov_2d_intercept(X_b, y3_b, y4_b)
        period_bins.append({
            "bin_h": f"{lo:g}-{hi:g}" if hi < 1e5 else f">{lo:g}",
            "n": int(n_b),
            "P_med_h": round(pmed, 2),
            "dw3": pair_ols_stats(sub, "dw3"),
            "dw4": pair_ols_stats(sub, "dw4"),
            "dw34": pair_ols_stats(sub, "dw34"),
            "dlnS": pair_ols_stats(sub, "dlnS"),
            "corr_w3_w4_hc1": round(corr34, 4),
            "_cov34_inv": np.linalg.inv(cov34),
        })

    # 5-bin pole-latitude scaling + exact sin|beta| rejection test
    o_edges = [(0.0, 20.0), (20.0, 40.0), (40.0, 60.0), (60.0, 75.0), (75.0, 90.1)]
    obliq_bins = []
    for lo, hi in o_edges:
        sub = [x for x in all_pairs if x["absP"] < 60.0 and lo <= x["plat"] < hi]
        lmid = float(np.median([x["plat"] for x in sub])) if sub else 0.5 * (lo + min(hi, 90.0))
        obliq_bins.append({
            "bin_deg": f"{lo:g}-{min(hi, 90.0):g}",
            "n": int(len(sub)),
            "lat_mid_deg": round(lmid, 2),
            "dw3": pair_ols_stats(sub, "dw3"),
            "dw4": pair_ols_stats(sub, "dw4"),
            "dlnS": pair_ols_stats(sub, "dlnS"),
        })

    sin_l = np.sin(np.radians([b["lat_mid_deg"] for b in obliq_bins]))
    sin_beta_test = {"note": "Inverse-variance fit of A*sin|beta| through zero across the 5 bin medians (df=4). Formally rejects an exact sin|beta| flux law for W3 and W4 while showing general strengthening with pole latitude (W3 strengthens across all five bins; W4 softens slightly from -0.0932 to -0.0869 mag in the highest bin)."}
    for k_out, k_in, sc in [("W3", "dw3", 1.0), ("W4", "dw4", 1.0), ("100_dlnS", "dlnS", 100.0)]:
        yv = np.array([sc * b[k_in]["est"] for b in obliq_bins], dtype=np.float64)
        ev = np.array([sc * b[k_in]["se"] for b in obliq_bins], dtype=np.float64)
        amp = float(np.sum(yv * sin_l / (ev ** 2)) / np.sum((sin_l ** 2) / (ev ** 2)))
        chi2_4 = float(np.sum(((yv - amp * sin_l) / ev) ** 2))
        # Exact chi-square(df=4) survival function: (1 + x/2)*exp(-x/2)
        p_4 = (1.0 + 0.5 * chi2_4) * math.exp(-0.5 * chi2_4)
        sin_beta_test[k_out] = {
            "amp_mag" if sc == 1.0 else "amp_pct": round(amp, 5),
            "chi2_4dof": round(chi2_4, 2),
            "p_value": float(f"{p_4:.6g}"),
            "exact_sine_law_rejected_at_0p01": bool(p_4 < 0.01),
        }

    low_proj_diag = {
        "n_0_20_deg": int(len(low_proj)),
        "mean_abs_p_dot_obs": round(float(np.mean([x["po_abs_mean"] for x in low_proj])), 3),
        "mean_abs_w3d_projection": round(float(np.mean([x["w3d_abs"] for x in low_proj])), 3),
        "n_full_geom_consistent": int(len(low_proj_consistent)),
        "n_simple_vs_full_geom_disagree": int(len(low_proj) - len(low_proj_consistent)),
        "full_geom_consistent_dw3": pair_ols_stats(low_proj_consistent, "dw3"),
        "terminology_note": "Low-projection control (not a geometrically pole-on sample; mean |p.o| = 0.671).",
    }

    # Empirical attenuation & illustrative periodic Fourier TPM
    atten_emp = round(
        float(prim_stats["mean_w3d_abs"]) * float(fidelity_res["all_lat_gt_30_P_lt_60"]["attenuation_1_minus_2f"]),
        4,
    )
    tpm_grid_fine, tpm_meta_fine = solve_periodic_fourier_tpm(233.0, 20.0, 15.0, exact_spherical_phase=True, nlat=48, nlon=240)
    tpm_grid_coarse, tpm_meta_coarse = solve_periodic_fourier_tpm(233.0, 20.0, 15.0, exact_spherical_phase=True, nlat=24, nlon=120)
    tpm_grid_dlon20, _ = solve_periodic_fourier_tpm(233.0, 20.0, 15.0, exact_spherical_phase=False, nlat=48, nlon=240)
    tpm_res = fit_tpm_diagnostic(period_bins, tpm_grid_fine, tpm_meta_fine, tpm_grid_coarse, tpm_meta_coarse, tpm_grid_dlon20, Tss_ref=233.0, atten=atten_emp)

    # Strip internal numpy matrix before JSON serialization
    period_bins_clean = [{k: v for k, v in b.items() if not k.startswith("_")} for b in period_bins]

    # Disjoint single-side cross-section N=14,448 audit
    cross_res = run_cross_section_audit(
        rows,
        tamper_flip_spins=tamper_flip_spins,
        tamper_shuffle_seed=tamper_shuffle_seed,
        tamper_zero_lag=tamper_zero_lag,
    )

    # Dynamic acceptance gates covering EVERY retained claim in VERDICT.json!
    d1 = neowise_res["diagnostic_1_conditional_count_discordance"]
    d2a = neowise_res["diagnostic_2a_masiero2011_reconstruction"]
    d2b = neowise_res["diagnostic_2b_actual_irsa_v2_parameters"]
    d2c = neowise_res["diagnostic_2c_irsa_v2_out_of_sample_non_vaatainen"]
    d3 = neowise_res["diagnostic_3_new_raw_wise_observable_on_vaatainen_1328"]

    gate_archive_v2_infra = bool(
        d1["opposite_sign_frac"] > 0.25 and
        d2a["negative_branch_lt_m0p25"]["n"] >= 50 and
        d2a["negative_branch_lt_m0p25"]["pearson_r"] is not None and
        d2a["negative_branch_lt_m0p25"]["pearson_r"] < -0.90 and
        d2a["model_separated_gt_0p15"]["as_distributed_preferred"]["z"] is not None and
        d2a["model_separated_gt_0p15"]["as_distributed_preferred"]["z"] < -4.0 and
        d2a["model_separated_gt_0p15"]["reversal_preferred"]["z"] is not None and
        d2a["model_separated_gt_0p15"]["reversal_preferred"]["z"] > +4.0 and
        d2b["policy_all_1435_reverse_391_v2_separated"]["reassigned"]["z"] < -5.0 and
        d2b["policy_v2_model_separated_980_reverse_391"]["reassigned"]["z"] < -7.0 and
        d2c["w3_count_discordance_ge4"]["opposite_frac"] > 0.30 and
        d2c["forward_model_control_and_agreement"]["agree_frac"] > 0.80 and
        d3["dw3"]["z"] < -15.0 and d3["dlnS"]["z"] > +8.0
    )
    gate_within_object_lag = bool(
        prim_stats["dw3"]["est"] < -0.05 and prim_stats["dw3"]["z"] < -15.0 and
        prim_stats["dw4"]["est"] < -0.04 and prim_stats["dw4"]["z"] < -15.0 and
        prim_stats["dlnS"]["est"] > 0.005 and prim_stats["dlnS"]["z"] > 7.0 and
        pr_split["dw3"]["prograde"]["est"] < -0.02 and pr_split["dw3"]["retrograde"]["est"] < -0.05 and
        perm_w3["exceed_count"] == 0 and perm_dlnS["exceed_count"] == 0 and
        perm_strat["outcomes"]["dw3"]["exceed_count"] == 0 and
        perm_strat["outcomes"]["dlnS"]["exceed_count"] == 0 and
        conf_battery["exclude_swap_audit"]["dw3"]["z"] < -8.0 and
        conf_battery["exclude_swap_audit"]["dlnS"]["z"] > 3.0 and
        conf_battery["chawla_p_ge_0p8"]["dw3"]["z"] < -20.0
    )
    gate_w1_control = bool(
        abs(four_band["W1"]["z"]) < 2.0 and
        abs(four_band_common["W1"]["z"]) < 2.0 and
        four_band_common["W3"]["z"] < -8.0 and
        four_band_common["W4"]["z"] < -8.0
    )
    gate_geometry_and_slow_controls = bool(
        abs(conf_battery["control_slow_gt_300h"]["dlnS"]["z"]) < 2.0 and
        abs(conf_battery["control_slow_gt_300h"]["dw3"]["z"]) < 2.0 and
        abs(conf_battery["control_low_proj_lt_20deg"]["dw3"]["z"]) < 2.0 and
        abs(conf_battery["control_low_proj_geom_consistent"]["dw3"]["z"]) < 2.0 and
        abs(obliq_bins[-1]["dw3"]["est"]) > abs(obliq_bins[1]["dw3"]["est"]) > abs(obliq_bins[0]["dw3"]["est"])
    )
    gate_cross_section = bool(
        cross_res["subgroups_2x2"]["full_single_side"]["z"] > 6.0 and
        cross_res["ols_covariates"]["z"] > 8.0 and
        cross_res["ols_plus_lon_harmonics_and_prog_x_lon"]["z"] > 3.0 and
        cross_res["permutation_null_10000"]["exceed_count"] == 0
    )
    gate_tpm_stability = bool(tpm_res["grid_stability_within_tolerance"])
    all_passed = bool(
        gate_archive_v2_infra and gate_within_object_lag and gate_w1_control and
        gate_geometry_and_slow_controls and gate_cross_section and gate_tpm_stability
    )

    results = {
        "front": 86,
        "release_version": "bundle_p2_v5",
        "w3_minus_w4_offset_mag": w34_off,
        "dynamic_verdict": {
            "all_core_criteria_passed": all_passed,
            "status": "CONFIRMED_NARROWER_DUAL_E2_INFRA_AND_PHYS" if all_passed else "FAILED_DYNAMIC_ACCEPTANCE_CRITERIA",
            "gate_archive_v2_infra": gate_archive_v2_infra,
            "gate_within_object_lag": gate_within_object_lag,
            "gate_w1_reflected_control": gate_w1_control,
            "gate_geometry_and_slow_controls": gate_geometry_and_slow_controls,
            "gate_cross_section_14448": gate_cross_section,
            "gate_tpm_solver_stability": gate_tpm_stability,
        },
        "within_object_pairs": {
            "primary_N1613": prim_stats,
            "four_band_spectrum": four_band,
            "four_band_common_subset": four_band_common,
            "prograde_vs_retrograde": pr_split,
            "permutations_10000": {
                "dw3": perm_w3, "dw4": perm_w4, "dlnS": perm_dlnS, "dw1_control": perm_w1,
            },
            "time_stratified_permutations_192": perm_strat,
            "confounder_battery": conf_battery,
            "period_scaling_7bins": period_bins_clean,
            "obliquity_scaling_5bins": obliq_bins,
            "obliquity_sin_beta_rejection_test": sin_beta_test,
            "low_projection_control_diagnostics": low_proj_diag,
        },
        "tpm_and_yarkovsky_illustrative_diagnostic": tpm_res,
        "neowise_v2_archive_forensics": neowise_res,
        "cross_section_single_side": cross_res,
        "gaia_vs_dh_spin_fidelity": fidelity_res,
    }

    # Write strict RFC 8259 JSON and deterministic CSV outputs
    with open(os.path.join(out_dir, "outputs", "results_summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")

    with open(os.path.join(out_dir, "outputs", "period_scaling_7bins.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["bin_h", "n", "P_med_h", "dw3_mag", "dw3_se", "dw3_z", "dw4_mag", "dw4_se", "dw4_z", "dw34_mag", "dw34_se", "dw34_z", "dlnS", "dlnS_se", "dlnS_z", "corr_w3_w4_hc1"])
        for b in period_bins_clean:
            w.writerow([b["bin_h"], b["n"], b["P_med_h"],
                        b["dw3"]["est"], b["dw3"]["se"], b["dw3"]["z"],
                        b["dw4"]["est"], b["dw4"]["se"], b["dw4"]["z"],
                        b["dw34"]["est"], b["dw34"]["se"], b["dw34"]["z"],
                        b["dlnS"]["est"], b["dlnS"]["se"], b["dlnS"]["z"], b["corr_w3_w4_hc1"]])

    with open(os.path.join(out_dir, "outputs", "confounder_battery_paired.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["subgroup", "n", "dw3_mag", "dw3_se", "dw3_z", "dw4_mag", "dw4_se", "dw4_z", "dlnS_pct", "dlnS_se_pct", "dlnS_z"])
        for nm, _ in conf_defs:
            c = conf_battery[nm]
            w.writerow([nm, c["n"],
                        c["dw3"]["est"], c["dw3"]["se"], c["dw3"]["z"],
                        c["dw4"]["est"], c["dw4"]["se"], c["dw4"]["z"],
                        round(100.0 * c["dlnS"]["est"], 4), round(100.0 * c["dlnS"]["se"], 4), c["dlnS"]["z"]])

    with open(os.path.join(out_dir, "outputs", "neowise_swap_by_number.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["sample", "number_bin", "n_large_diff", "n_opposite_sign", "opposite_frac", "wilson_95_lo", "wilson_95_hi", "corr_dn"])
        for b in swap_csv_rows:
            w.writerow([b["sample"], b["bin"], b["n"], b["n_opposite"], b["opposite_frac"], b["wilson_95_lo"], b["wilson_95_hi"], "" if b["corr_dn"] is None else b["corr_dn"]])

    with open(os.path.join(out_dir, "outputs", "neowise_v2_candidate_assignments.csv"), "w", encoding="utf-8", newline="\n") as f:
        cols_c = list(cand_rows_export[0].keys())
        w = csv.writer(f)
        w.writerow(cols_c)
        for row in cand_rows_export:
            w.writerow([row[c] for c in cols_c])

    if not skip_figures:
        generate_figures(out_dir, results, nulls_w3, period_bins_clean, obliq_bins, tpm_grid_fine, bim_pts, bim_ratios)

    return results


def main():
    parser = argparse.ArgumentParser(description="Reproduce all Front 86 bundle_p2_v5 offline science results and figures.")
    parser.add_argument("--data-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
    parser.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    parser.add_argument("--skip-figures", action="store_true")
    parser.add_argument("--tamper-flip-spins", action="store_true")
    parser.add_argument("--tamper-shuffle-seed", type=int, default=None)
    parser.add_argument("--tamper-zero-lag", action="store_true")
    parser.add_argument("--tamper-unswap-neowise", action="store_true")
    args = parser.parse_args()

    res = run_pipeline(
        args.data_dir, args.out_dir,
        skip_figures=args.skip_figures,
        tamper_flip_spins=args.tamper_flip_spins,
        tamper_shuffle_seed=args.tamper_shuffle_seed,
        tamper_zero_lag=args.tamper_zero_lag,
        tamper_unswap_neowise=args.tamper_unswap_neowise,
    )
    dv = res["dynamic_verdict"]
    p1 = res["within_object_pairs"]["primary_N1613"]
    d1 = res["neowise_v2_archive_forensics"]["diagnostic_1_conditional_count_discordance"]
    d2b = res["neowise_v2_archive_forensics"]["diagnostic_2b_actual_irsa_v2_parameters"]
    d2c = res["neowise_v2_archive_forensics"]["diagnostic_2c_irsa_v2_out_of_sample_non_vaatainen"]
    cs = res["cross_section_single_side"]
    print(f"[FRONT 86 v5] status={dv['status']}")
    print(f"  Within-object (N={p1['n_primary']}, disjoint excl audit N={p1['disjoint_exclude_swap_audit_n']}): W3={p1['dw3']['est']:+.4f} (z={p1['dw3']['z']:.1f}), W4={p1['dw4']['est']:+.4f} (z={p1['dw4']['z']:.1f}), dlnS={100*p1['dlnS']['est']:+.3f}% (z={p1['dlnS']['z']:+.1f}), W1_ctrl z={res['within_object_pairs']['four_band_spectrum']['W1']['z']:+.2f}")
    print(f"  Archive V2.0: cond_cnt={d1['n_opposite_sign']}/{d1['n_selected_abs_dN_ge4']} ({100*d1['opposite_sign_frac']:.2f}%), IRSA_V2_1435 z={d2b['policy_all_1435_reverse_391_v2_separated']['original']['z']:.3f}->{d2b['policy_all_1435_reverse_391_v2_separated']['reassigned']['z']:.3f}, OOS_W3={d2c['w3_count_discordance_ge4']['n_opposite']}/{d2c['w3_count_discordance_ge4']['n']} ({100*d2c['w3_count_discordance_ge4']['opposite_frac']:.2f}%)")
    print(f"  Single-side (N={cs['n_primary_single_side']}): 2x2={cs['subgroups_2x2']['full_single_side']['est_pct']:+.3f}% (z={cs['subgroups_2x2']['full_single_side']['z']:+.2f}), OLS_lon={cs['ols_plus_lon_harmonics_and_prog_x_lon']['est_pct']:+.3f}% (z={cs['ols_plus_lon_harmonics_and_prog_x_lon']['z']:+.2f})")
    if not dv["all_core_criteria_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
