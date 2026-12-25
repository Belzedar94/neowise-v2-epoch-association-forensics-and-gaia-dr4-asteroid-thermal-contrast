#!/usr/bin/env python3
"""
Strictly Fail-Closed Offline P2 v5 Verification & Adversarial Tamper-Test Suite for Front 86:
  - NASA/IPAC NEOWISE V2.0 Epoch-Association Forensics (S . E2 . [INFRA])
  - Within-Object & Single-Side Asteroid Diurnal Thermal Contrast (A . E2 . [PHYS])

Trusted Certification Command (external pin published outside bound narratives):
  python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 <PIN>

Note: Local resealing (--seal) is strictly a build-time packaging step and cannot be
combined with --expected-manifest-sha256.

Verifies (zero hardcoded output hashes, bare Python 3.12 stdlib + numpy):
  1. Static AST audit: 0 network/pandas/duckdb/scipy imports, 0 warnings.filterwarnings calls.
  2. External SHA256SUMS.txt digest pin check BEFORE trusting the manifest (when supplied).
  3. Zero-exemption SHA256SUMS.txt manifest audit: rejects duplicate paths, malformed lines,
     missing files, mismatched digests, nested data/SHA256SUMS.txt, and __pycache__ artifacts;
     verifies all 4 bound narrative documents (VERDICT.json, REPORT.md, RED_TEAM_AUDIT.md,
     GATE_V0_REPORT.md) inside the bundle and byte-parity with top-level copies when present.
  4. Strict RFC 8259 JSON compliance (rejects NaN/Infinity, duplicate keys, AND any empty or
     whitespace/untrimmed JSON key across ALL JSON files) & 0 U+2013/U+2014 dashes.
  5. Pre-parse raw csv.reader schema check across ALL bundle CSVs (non-empty unique trimmed
     column names, required columns present, strict constant row width on every row) BEFORE
     any csv.DictReader call or science replay.
  6. Canonical signed decimal representation (`^-?(?:0|[1-9][0-9]*)$`) AND strict 1-to-1
     integer bijection between number_mp and signed 64-bit Gaia source_id within AND across
     wise_gaia_epoch_aggregates.csv and gaia_dh_spin_agreement.csv (enforced in BOTH
     verify_offline.py and standalone reproduce_all.py before science replay).
  7. Closed 132/132 VERDICT.json headline_metrics schema & strict Python/JSON type equality
     using immutable tuple paths `tuple[str | int, ...]` (NEVER dot-joined or dropping empty
     keys; full leaf map dict[tuple, Any] with zero duplicate tuples, exact tuple-set equality
     failing closed on ANY unlisted leaf of ANY type including strings, None, or empty
     containers, strict `type(actual) is type(expected)`, deriving
     tpm_and_yarkovsky_illustrative_diagnostic_not_e2.solver directly from live structured
     solver fields) + strict recursive type-aware full-dict parity of outputs/results_summary.json.
  8. Two independent cold replays + populated in-situ replay under `python -B -W error::RuntimeWarning`
     with poisoned HTTP/HTTPS proxies: 0 B stderr, 100% byte-identical outputs across all 4 replays.
  9. 16 permanent automated negative tamper tests (T1-T15 from R1/R2/R3/R4 with T12 verifying BOTH
     verify_offline.py and standalone reproduce_all.py exit rc=1 on leading-zero & canonical-duplicate
     Gaia ID mutations + T16 reproducing Astra R4's exact counterexample verbatim: empty-key wrapper
     around .solver inside headline_metrics -> CLI rc=1 before replay + direct tuple-map check +
     dot-containing key non-collision check + whitespace/untrimmed key rejection).
"""
import argparse
import ast
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

BUNDLE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONT_DIR = os.path.dirname(BUNDLE_DIR)
DATA_DIR = os.path.join(BUNDLE_DIR, "data")
REPRO_SCRIPT = os.path.join(BUNDLE_DIR, "reproduce_all.py")

BOUND_NARRATIVE_RELPATHS = [
    "GATE_V0_REPORT.md",
    "RED_TEAM_AUDIT.md",
    "REPORT.md",
    "VERDICT.json",
]

GENERATED_RELPATHS = [
    "outputs/results_summary.json",
    "outputs/period_scaling_7bins.csv",
    "outputs/confounder_battery_paired.csv",
    "outputs/neowise_swap_by_number.csv",
    "outputs/neowise_v2_candidate_assignments.csv",
    "figures/fig1_within_object_multiband_and_nulls.png",
    "figures/fig2_period_obliquity_tpm_scaling.png",
    "figures/fig3_neowise_v2_epoch_swap_bug.png",
    "figures/fig4_population_cross_section_and_confounders.png",
]

FORBIDDEN_IMPORTS = {
    "requests", "urllib", "urllib3", "http", "socket", "ftplib",
    "aiohttp", "httpx", "astroquery", "duckdb", "pandas", "pyarrow", "scipy",
}

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
CANONICAL_SIGNED_INT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
CANONICAL_POS_INT_RE = re.compile(r"^[1-9][0-9]*$")

DATA_CSV_REQUIRED_COLS = {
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

OUTPUT_CSV_REQUIRED_COLS = {
    "confounder_battery_paired.csv": [
        "subgroup", "n", "dw3_mag", "dw3_se", "dw3_z",
        "dw4_mag", "dw4_se", "dw4_z", "dlnS_pct", "dlnS_se_pct", "dlnS_z",
    ],
    "neowise_swap_by_number.csv": [
        "sample", "number_bin", "n_large_diff", "n_opposite_sign",
        "opposite_frac", "wilson_95_lo", "wilson_95_hi", "corr_dn",
    ],
    "neowise_v2_candidate_assignments.csv": [
        "number_mp", "v2_ref_E", "v2_ref_L", "v2_jd_E", "v2_jd_L",
        "v2_eta_E", "v2_eta_L", "dn_v2_w3", "dn_allsky_qual",
        "model_sep_w3_mag", "err_as_distributed_mag", "err_reversed_mag",
        "candidate_status",
    ],
    "period_scaling_7bins.csv": [
        "bin_h", "n", "P_med_h", "dw3_mag", "dw3_se", "dw3_z",
        "dw4_mag", "dw4_se", "dw4_z", "dw34_mag", "dw34_se", "dw34_z",
        "dlnS", "dlnS_se", "dlnS_z", "corr_w3_w4_hc1",
    ],
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(bundle_dir, quiet=False):
    entries = []
    root_sha = os.path.normpath(os.path.join(bundle_dir, "SHA256SUMS.txt"))
    for root, dirs, files in os.walk(bundle_dir):
        if "__pycache__" in dirs:
            raise AssertionError(f"Refusing to seal bundle containing __pycache__: {os.path.join(root, '__pycache__')}")
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(root, fn)
            if os.path.normpath(full) == root_sha:
                continue
            rel = os.path.relpath(full, bundle_dir).replace("\\", "/")
            entries.append((sha256_file(full), rel))
    entries.sort(key=lambda x: x[1])
    with open(root_sha, "w", encoding="utf-8", newline="\n") as fp:
        for digest, rel in entries:
            fp.write(f"{digest}  {rel}\n")
    manifest_digest = sha256_file(root_sha)
    if not quiet:
        print(f"[SEAL] Wrote {root_sha} with {len(entries)} file digests (SHA256SUMS.txt sha256={manifest_digest}).")
    return entries, manifest_digest


def verify_manifest(bundle_dir, expected_manifest_sha256=None, require_bound_narratives=True):
    sha_path = os.path.join(bundle_dir, "SHA256SUMS.txt")
    if not os.path.exists(sha_path):
        raise FileNotFoundError(f"Missing {sha_path}")

    manifest_sha = sha256_file(sha_path)
    if expected_manifest_sha256 is not None:
        exp = expected_manifest_sha256.strip().lower()
        if manifest_sha != exp:
            raise AssertionError(f"External SHA256SUMS.txt pin mismatch: expected {exp}, got {manifest_sha}")

    manifest_files = {}
    with open(sha_path, "r", encoding="utf-8") as fp:
        for lineno, raw_line in enumerate(fp, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2:
                raise AssertionError(f"Malformed SHA256SUMS.txt line {lineno}: {line!r}")
            digest, rel = parts[0].strip(), parts[1].strip()
            if not HEX64_RE.match(digest):
                raise AssertionError(f"Invalid SHA256 digest on line {lineno}: {digest!r}")
            if "\\" in rel or rel.startswith("/") or rel.startswith("..") or "/../" in rel or rel == "SHA256SUMS.txt":
                raise AssertionError(f"Illegal relative path in SHA256SUMS.txt line {lineno}: {rel!r}")
            if rel in manifest_files:
                raise AssertionError(f"Duplicate relative path in SHA256SUMS.txt line {lineno}: {rel!r}")
            manifest_files[rel] = digest

    if require_bound_narratives:
        missing_nar = [p for p in BOUND_NARRATIVE_RELPATHS if p not in manifest_files]
        if missing_nar:
            raise AssertionError(f"Bound narrative files missing from SHA256SUMS.txt: {missing_nar}")

    # Zero-exemption walk: ONLY the single root SHA256SUMS.txt is excluded (rejects nested data/SHA256SUMS.txt & __pycache__!)
    root_sha_norm = os.path.normpath(sha_path)
    actual_files = set()
    for root, dirs, files in os.walk(bundle_dir):
        for fn in files:
            full = os.path.join(root, fn)
            if os.path.normpath(full) == root_sha_norm:
                continue
            rel = os.path.relpath(full, bundle_dir).replace("\\", "/")
            actual_files.add(rel)

    missing = sorted(set(manifest_files.keys()) - actual_files)
    if missing:
        raise FileNotFoundError(f"Missing manifest files: {missing}")
    untracked = sorted(actual_files - set(manifest_files.keys()))
    if untracked:
        raise AssertionError(f"Untracked files not in SHA256SUMS.txt: {untracked}")

    for rel, expected in sorted(manifest_files.items()):
        full = os.path.join(bundle_dir, rel)
        actual = sha256_file(full)
        if actual != expected:
            raise AssertionError(f"SHA256 mismatch for {rel}: expected {expected}, got {actual}")

    print(f"[MANIFEST] PASS: {len(manifest_files)}/{len(manifest_files)} files verified byte-exact, 0 missing, 0 untracked (manifest sha256={manifest_sha}).")
    return len(manifest_files), manifest_sha


def check_narrative_sync(bundle_dir, front_dir):
    synced = 0
    for rel in BOUND_NARRATIVE_RELPATHS:
        in_b = os.path.join(bundle_dir, rel)
        if not os.path.exists(in_b):
            raise FileNotFoundError(f"Missing bound narrative inside bundle: {rel}")
        top = os.path.join(front_dir, rel)
        if os.path.exists(top):
            if sha256_file(in_b) != sha256_file(top):
                raise AssertionError(f"Top-level {rel} is out of sync with bound {in_b}!")
            synced += 1
    if synced == len(BOUND_NARRATIVE_RELPATHS):
        print(f"[NARRATIVE_SYNC] PASS: all {synced} bound narratives are byte-identical to top-level copies.")
    else:
        print(f"[NARRATIVE_SYNC] PASS: standalone bundle mode ({len(BOUND_NARRATIVE_RELPATHS)} bound narratives verified inside bundle).")


def static_ast_audit():
    for path in (REPRO_SCRIPT, os.path.abspath(__file__)):
        src = open(path, "r", encoding="utf-8").read()
        tree = ast.parse(src, filename=path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top in FORBIDDEN_IMPORTS:
                        raise AssertionError(f"Forbidden import '{top}' in {os.path.basename(path)}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                top = node.module.split(".")[0]
                if top in FORBIDDEN_IMPORTS:
                    raise AssertionError(f"Forbidden import-from '{top}' in {os.path.basename(path)}")
            elif isinstance(node, ast.Attribute) and node.attr == "filterwarnings":
                raise AssertionError(f"Forbidden warnings.filterwarnings in {os.path.basename(path)}")
    print("[AST_AUDIT] PASS: 0 forbidden network/heavy imports, 0 warnings.filterwarnings calls.")


def _reject_json_constant(val):
    raise ValueError(f"Non-RFC8259 constant: {val}")


def _strict_object_pairs_hook(pairs):
    obj = {}
    for k, v in pairs:
        if not isinstance(k, str) or k == "" or k.strip() != k:
            raise ValueError(f"Illegal empty or untrimmed JSON key: {k!r}")
        if k in obj:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        obj[k] = v
    return obj


def loads_strict_json(txt):
    return json.loads(txt, parse_constant=_reject_json_constant, object_pairs_hook=_strict_object_pairs_hook)


def load_strict_json(path):
    with open(path, "r", encoding="utf-8") as fp:
        return loads_strict_json(fp.read())


def _assert_no_empty_or_untrimmed_keys(obj, prefix=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if type(k) is not str or k == "" or k.strip() != k:
                raise AssertionError(f"Illegal empty or untrimmed JSON key {k!r} under {prefix!r}")
            _assert_no_empty_or_untrimmed_keys(v, prefix + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_no_empty_or_untrimmed_keys(v, prefix + (i,))


def check_strict_json_and_dashes(target_dir):
    n_json = 0
    n_text = 0
    for root, dirs, files in os.walk(target_dir):
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, target_dir).replace("\\", "/")
            ext = os.path.splitext(fn)[1].lower()
            if ext == ".json":
                txt = open(full, "r", encoding="utf-8").read()
                loads_strict_json(txt)
                n_json += 1
            if ext in (".py", ".md", ".json", ".csv", ".txt"):
                txt = open(full, "r", encoding="utf-8").read()
                if "\u2013" in txt or "\u2014" in txt:
                    raise AssertionError(f"Forbidden U+2013/U+2014 dash found in {rel}")
                n_text += 1
    print(f"[RFC8259+DASHES] PASS: {n_json} JSON files strict-valid (unique non-empty trimmed keys, finite constants), {n_text} text/code files have 0 U+2013/U+2014 dashes.")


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


def validate_all_bundle_csvs(bundle_dir):
    """Validate every CSV file in data/ and outputs/ (and any other CSV in bundle_dir) BEFORE any DictReader or replay."""
    checked = set()
    data_dir = os.path.join(bundle_dir, "data")
    out_dir = os.path.join(bundle_dir, "outputs")
    for fn, req in sorted(DATA_CSV_REQUIRED_COLS.items()):
        full = os.path.normpath(os.path.join(data_dir, fn))
        if not os.path.exists(full):
            raise FileNotFoundError(f"Missing required data CSV: {full}")
        validate_csv_schema(full, required_cols=req, min_rows=1)
        checked.add(full)
    for fn, req in sorted(OUTPUT_CSV_REQUIRED_COLS.items()):
        full = os.path.normpath(os.path.join(out_dir, fn))
        if not os.path.exists(full):
            raise FileNotFoundError(f"Missing required output CSV: {full}")
        validate_csv_schema(full, required_cols=req, min_rows=1)
        checked.add(full)
    for root, dirs, files in os.walk(bundle_dir):
        dirs.sort()
        for fn in sorted(files):
            if fn.lower().endswith(".csv"):
                full = os.path.normpath(os.path.join(root, fn))
                if full not in checked:
                    validate_csv_schema(full, required_cols=None, min_rows=1)
                    checked.add(full)
    print(f"[CSV_SCHEMA] PASS: {len(checked)}/{len(checked)} CSV files verified (unique trimmed headers, required columns, strict constant row width).")
    return len(checked)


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
    """Enforce raw CSV schema checks, canonical decimal strings, AND strict 1-to-1 integer bijection for Gaia source_id across all tables."""
    # Validate ALL data CSV schemas with raw csv.reader BEFORE opening any csv.DictReader!
    for fn, req in sorted(DATA_CSV_REQUIRED_COLS.items()):
        full = os.path.join(data_dir, fn)
        if not os.path.exists(full):
            raise FileNotFoundError(f"Missing required data CSV: {full}")
        validate_csv_schema(full, required_cols=req, min_rows=1)

    num_to_sid = {}
    sid_to_num = {}
    seen_num_side = set()
    by_num = {}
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
            by_num.setdefault(num, {})[side] = r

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

    return n_rows, len(num_to_sid), by_num


def _path_sort_key(path):
    return tuple((0, part) if type(part) is int else (1, part) for part in path)


def _get_nested(obj, path):
    if type(path) is not tuple:
        raise AssertionError(f"JSON path must be an immutable tuple, got {type(path).__name__}: {path!r}")
    cur = obj
    for part in path:
        if type(part) is int:
            if type(cur) is not list:
                raise AssertionError(f"Expected list for index {part!r} in path {path!r}, got {type(cur).__name__}")
            cur = cur[part]
        elif type(part) is str:
            if type(cur) is not dict:
                raise AssertionError(f"Expected dict for key {part!r} in path {path!r}, got {type(cur).__name__}")
            cur = cur[part]
        else:
            raise AssertionError(f"Invalid path element {part!r} ({type(part).__name__}) in path {path!r}")
    return cur


def _iter_leaf_paths(obj, prefix=()):
    """Yield (immutable_tuple_path, leaf_value) using exact object keys (str) and list indices (int)."""
    if type(prefix) is not tuple:
        raise AssertionError(f"Path prefix must be an immutable tuple, got {type(prefix).__name__}")
    if isinstance(obj, dict):
        if not obj:
            yield prefix, obj
            return
        for k, v in obj.items():
            if type(k) is not str:
                raise AssertionError(f"Non-string JSON object key {k!r} under {prefix!r}")
            yield from _iter_leaf_paths(v, prefix + (k,))
    elif isinstance(obj, list):
        if not obj:
            yield prefix, obj
            return
        for i, v in enumerate(obj):
            yield from _iter_leaf_paths(v, prefix + (i,))
    else:
        yield prefix, obj


def _collect_leaf_map(obj, prefix=()):
    """Collect complete dict[tuple[str | int, ...], Any] leaf map, failing closed on any duplicate tuple."""
    leaves = {}
    for path, val in _iter_leaf_paths(obj, prefix=prefix):
        if path in leaves:
            raise AssertionError(f"Duplicate leaf path tuple: {path!r}")
        leaves[path] = val
    return leaves


def _strict_json_equal(a, b):
    """Recursive JSON equality enforcing exact Python type identity (so False != 0 and True != 1)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return False
        return all(_strict_json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        if len(a) != len(b):
            return False
        return all(_strict_json_equal(x, y) for x, y in zip(a, b))
    return a == b


def _derive_tpm_solver_summary(tpm):
    """Independently derive the exact expected TPM solver string from live structured dark-ring & residual fields."""
    sf = tpm["solver_fine_240x48"]
    sc = tpm["solver_coarse_120x24"]
    dark_exact_zero = (
        type(sf.get("n_dark_ring_evals")) is int and sf["n_dark_ring_evals"] > 0
        and type(sc.get("n_dark_ring_evals")) is int and sc["n_dark_ring_evals"] > 0
        and type(sf.get("max_dark_ring_u")) is float and sf["max_dark_ring_u"] == 0.0
        and type(sc.get("max_dark_ring_u")) is float and sc["max_dark_ring_u"] == 0.0
        and type(sf.get("max_dark_ring_residual")) is float and sf["max_dark_ring_residual"] == 0.0
        and type(sc.get("max_dark_ring_residual")) is float and sc["max_dark_ring_residual"] == 0.0
    )
    res_ok = (
        type(sf.get("max_equation_residual")) is float and sf["max_equation_residual"] < 1e-12
        and type(sc.get("max_equation_residual")) is float and sc["max_equation_residual"] < 1e-12
        and dark_exact_zero
    )
    grid_stable = type(tpm.get("grid_stability_within_tolerance")) is bool and tpm["grid_stability_within_tolerance"]
    dark_clause = "exact u=0 on permanently dark rings" if dark_exact_zero else "NONZERO dark-ring u or residual"
    res_clause = (
        "global residual < 1e-12 across all rings"
        if res_ok
        else f"global residual = {max(sf['max_equation_residual'], sc['max_equation_residual']):.3e}"
    )
    stab_clause = (
        f"{sc['nlon']}x{sc['nlat']} vs {sf['nlon']}x{sf['nlat']} stability verified"
        if grid_stable
        else f"{sc['nlon']}x{sc['nlat']} vs {sf['nlon']}x{sf['nlat']} stability FAILED"
    )
    expected = f"Periodic semi-infinite Fourier Newton solver ({dark_clause}; {res_clause}; {stab_clause})"
    if type(tpm.get("solver_summary")) is not str or tpm.get("solver_summary") != expected:
        raise AssertionError(
            f"results_summary.json solver_summary mismatch: got {tpm.get('solver_summary')!r}, derived {expected!r}"
        )
    return expected


def check_verdict_parity(vd, summary):
    """
    Closed 132/132 schema & strict Python/JSON type verification of EVERY leaf under
    VERDICT.json['headline_metrics'] against regenerated outputs/results_summary.json.
    Fails closed on ANY unlisted leaf of ANY type (float, int, bool, str, None, empty dict/list),
    any missing leaf, any strict type mismatch (e.g. int 0 vs bool False), or any value mismatch.
    """
    if type(vd.get("release_version")) is not str or vd.get("release_version") != summary.get("release_version"):
        raise AssertionError(f"VERDICT.json release_version {vd.get('release_version')!r} != {summary.get('release_version')!r}")
    if type(vd.get("verdict")) is not str or vd.get("verdict") != summary["dynamic_verdict"]["status"]:
        raise AssertionError(f"VERDICT.json verdict {vd.get('verdict')!r} != {summary['dynamic_verdict']['status']!r}")

    hm = vd.get("headline_metrics")
    if type(hm) is not dict:
        raise AssertionError(f"VERDICT.json headline_metrics must be a dict, got {type(hm).__name__}")
    nw = summary["neowise_v2_archive_forensics"]
    d1 = nw["diagnostic_1_conditional_count_discordance"]
    d2a = nw["diagnostic_2a_masiero2011_reconstruction"]
    d2b = nw["diagnostic_2b_actual_irsa_v2_parameters"]
    d2c = nw["diagnostic_2c_irsa_v2_out_of_sample_non_vaatainen"]
    d3 = nw["diagnostic_3_new_raw_wise_observable_on_vaatainen_1328"]

    wo = summary["within_object_pairs"]
    p1 = wo["primary_N1613"]
    fb = wo["four_band_spectrum"]
    fbc = wo["four_band_common_subset"]
    pr = wo["prograde_vs_retrograde"]
    pm = wo["permutations_10000"]
    st = wo["time_stratified_permutations_192"]
    cb = wo["confounder_battery"]
    sb = wo["obliquity_sin_beta_rejection_test"]
    lp = wo["low_projection_control_diagnostics"]
    fd = summary["gaia_vs_dh_spin_fidelity"]
    tpm = summary["tpm_and_yarkovsky_illustrative_diagnostic"]
    cs = summary["cross_section_single_side"]

    bins_map = {b["bin"]: b for b in d1["by_asteroid_number"]}

    def _fmt_bin(b):
        return f"{b['n_opposite']}/{b['n']} = {100.0*b['opposite_frac']:.2f}% [{100.0*b['wilson_95_lo']:.2f}-{100.0*b['wilson_95_hi']:.2f}%]"

    def _fmt_cnt_ci(opp, n, ci):
        return f"{opp}/{n} ({100.0*opp/n:.2f}%, Wilson 95% CI {100.0*ci[0]:.2f}-{100.0*ci[1]:.2f}%)"

    def _fmt_oos_ci(sec):
        return f"{sec['n_opposite']}/{sec['n']} ({100.0*sec['opposite_frac']:.2f}%, Wilson {100.0*sec['wilson_95_ci'][0]:.2f}-{100.0*sec['wilson_95_ci'][1]:.2f}%)"

    fwd = d2c["forward_model_control_and_agreement"]
    fl0 = fd["flags_eq_0_lat_gt_30_P_lt_60"]
    sl_comp = fd["slow_rotators_P_gt_300h_lat_gt_30"]
    sl_aud = fd["slow_pair_181_reliability_audit"]
    tpm_f = tpm["fit_exact_phase_20deg_240x48"]
    tpm_d = tpm["fit_dlon_20deg_alpha_19p312deg_benchmark"]
    tpm_g = tpm["grid_refinement_240x48_vs_120x24"]
    yark = tpm["yarkovsky_illustrative_max_scaling"]

    # Map every single headline_metrics leaf tuple[str | int, ...] -> (expected_value, tolerance_or_None_for_exact)
    spec_entries = [
        # --- Archive forensics ---
        (("neowise_v2_archive_forensics", "conditional_count_discordance_ge4"), (_fmt_cnt_ci(d1["n_opposite_sign"], d1["n_selected_abs_dN_ge4"], d1["wilson_95_ci"]), None)),
        (("neowise_v2_archive_forensics", "conditional_count_bins_wilson_95", "lt_2000"), (_fmt_bin(bins_map["<2,000"]), None)),
        (("neowise_v2_archive_forensics", "conditional_count_bins_wilson_95", "2000_to_10000"), (_fmt_bin(bins_map["2,000-10,000"]), None)),
        (("neowise_v2_archive_forensics", "conditional_count_bins_wilson_95", "10000_to_50000"), (_fmt_bin(bins_map["10,000-50,000"]), None)),
        (("neowise_v2_archive_forensics", "conditional_count_bins_wilson_95", "ge_50000"), (_fmt_bin(bins_map[">=50,000"]), None)),
        (("neowise_v2_archive_forensics", "masiero2011_reconstruction_bimodal_r", "pos_n183"), (d2a["positive_branch_gt_0p25"]["pearson_r"], 1e-6)),
        (("neowise_v2_archive_forensics", "masiero2011_reconstruction_bimodal_r", "neg_n97"), (d2a["negative_branch_lt_m0p25"]["pearson_r"], 1e-6)),
        (("neowise_v2_archive_forensics", "masiero2011_reconstruction_bimodal_r", "intermediate_n"), (d2a["n_intermediate_abs_le_0p25"], 0)),
        (("neowise_v2_archive_forensics", "masiero2011_reconstruction_spin_blind_assign_447", "as_dist_n294_z"), (d2a["model_separated_gt_0p15"]["as_distributed_preferred"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "masiero2011_reconstruction_spin_blind_assign_447", "rev_n153_z"), (d2a["model_separated_gt_0p15"]["reversal_preferred"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "irsa_v2_1435_original_z"), (d2b["original_strict_1435_unaltered"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "irsa_v2_1435_reassigned_391_z"), (d2b["policy_all_1435_reverse_391_v2_separated"]["reassigned"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "irsa_v2_980_separated_original_z"), (d2b["policy_v2_model_separated_980_reverse_391"]["original"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "irsa_v2_980_separated_reassigned_391_z"), (d2b["policy_v2_model_separated_980_reverse_391"]["reassigned"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "n_total"), (d2c["n_oos_pairs_total"], 0)),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "w3_count_discordance_ge4"), (_fmt_oos_ci(d2c["w3_count_discordance_ge4"]), None)),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "w4_count_discordance_ge4"), (_fmt_oos_ci(d2c["w4_count_discordance_ge4"]), None)),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "count_vs_model_agreement"), (
            f"{fwd['n_agree']}/{fwd['n_pass_both_count_and_model']} ({100.0*fwd['agree_frac']:.2f}%; {fwd['n_retained_both']} retained, {fwd['n_reversed_both']} reversed)", None
        )),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "count_agreement_controls_n"), (fwd["count_agreement_controls"]["n"], 0)),
        (("neowise_v2_archive_forensics", "irsa_v2_oos_non_vaatainen", "count_agreement_controls_model_favors_reversal"), (fwd["count_agreement_controls"]["n_model_favors_reversal"], 0)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "n_pairs"), (d3["n_pairs"], 0)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dw3_mag"), (d3["dw3"]["est"], 1e-6)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dw3_z"), (d3["dw3"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dw4_mag"), (d3["dw4"]["est"], 1e-6)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dw4_z"), (d3["dw4"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dlnS_pct"), (100.0 * d3["dlnS"]["est"], 1e-4)),
        (("neowise_v2_archive_forensics", "new_raw_wise_observable_vaatainen_1328", "dlnS_z"), (d3["dlnS"]["z"], 1e-3)),
        (("neowise_v2_archive_forensics", "bulk_automated_swapping_recommended"), (nw["operational_recommendation"]["bulk_automated_swapping_recommended"], None)),

        # --- Within-object WISE x Gaia DR4 ---
        (("within_object_wise_gaia_dr4", "n_pairs_all_opposite_side"), (p1["n_pairs_all_gaia_opposite_side"], 0)),
        (("within_object_wise_gaia_dr4", "n_primary"), (p1["n_primary"], 0)),
        (("within_object_wise_gaia_dr4", "overlap_with_vaatainen_1328"), (p1["overlap_with_vaatainen_1328_raw_wise"], 0)),
        (("within_object_wise_gaia_dr4", "overlap_with_swap_audit_1443"), (p1["overlap_with_swap_audit_1443"], 0)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "n"), (cb["exclude_swap_audit"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dw3_mag"), (cb["exclude_swap_audit"]["dw3"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dw3_z"), (cb["exclude_swap_audit"]["dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dw4_mag"), (cb["exclude_swap_audit"]["dw4"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dw4_z"), (cb["exclude_swap_audit"]["dw4"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dlnS_pct"), (100.0 * cb["exclude_swap_audit"]["dlnS"]["est"], 1e-4)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "dlnS_z"), (cb["exclude_swap_audit"]["dlnS"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "disjoint_exclude_swap_audit", "common_4band_intersection_n"), (p1["disjoint_exclude_swap_audit_4band_counts"]["n_common_4band_intersection"], 0)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "n"), (cb["chawla_p_ge_0p8"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dw3_mag"), (cb["chawla_p_ge_0p8"]["dw3"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dw3_z"), (cb["chawla_p_ge_0p8"]["dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dw4_mag"), (cb["chawla_p_ge_0p8"]["dw4"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dw4_z"), (cb["chawla_p_ge_0p8"]["dw4"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dlnS_pct"), (100.0 * cb["chawla_p_ge_0p8"]["dlnS"]["est"], 1e-4)),
        (("within_object_wise_gaia_dr4", "chawla26_p_ge_0p8", "dlnS_z"), (cb["chawla_p_ge_0p8"]["dlnS"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dw3_mag"), (p1["dw3"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw3_se"), (p1["dw3"]["se"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw3_z"), (p1["dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dw3_perm_proj_obs"), (pm["dw3"]["obs_residualized_projection"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw3_perm_proj_ratio"), (pm["dw3"]["perm_ratio_projection"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dw3_perm_partial_ratio"), (pm["dw3"]["perm_ratio_partial_regression"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dw3_perm_exceed"), (pm["dw3"]["exceed_count"], 0)),
        (("within_object_wise_gaia_dr4", "dw3_perm_192strata_exceed"), (st["outcomes"]["dw3"]["exceed_count"], 0)),
        (("within_object_wise_gaia_dr4", "dw3_perm_192strata_null_mean"), (st["outcomes"]["dw3"]["restricted_null_mean"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw4_perm_192strata_null_mean"), (st["outcomes"]["dw4"]["restricted_null_mean"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dlnS_perm_192strata_null_mean_pct"), (100.0 * st["outcomes"]["dlnS"]["restricted_null_mean"], 1e-4)),
        (("within_object_wise_gaia_dr4", "p_mc_plus_one_floor"), (pm["dw3"]["p_mc_plus_one_floor"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw4_mag"), (p1["dw4"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw4_se"), (p1["dw4"]["se"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw4_z"), (p1["dw4"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dw34_mag"), (p1["dw34"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw34_se"), (p1["dw34"]["se"], 1e-6)),
        (("within_object_wise_gaia_dr4", "dw34_z"), (p1["dw34"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dlnS_pct"), (100.0 * p1["dlnS"]["est"], 1e-4)),
        (("within_object_wise_gaia_dr4", "dlnS_se_pct"), (100.0 * p1["dlnS"]["se"], 1e-4)),
        (("within_object_wise_gaia_dr4", "dlnS_z"), (p1["dlnS"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dlnS_recomp_pct"), (100.0 * p1["dlnS_recomp_from_epoch_w34"]["est"], 1e-4)),
        (("within_object_wise_gaia_dr4", "dlnS_recomp_z"), (p1["dlnS_recomp_from_epoch_w34"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "dE_pct"), (100.0 * p1["dE"]["est"], 1e-4)),
        (("within_object_wise_gaia_dr4", "dE_se_pct"), (100.0 * p1["dE"]["se"], 1e-4)),
        (("within_object_wise_gaia_dr4", "dE_z"), (p1["dE"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "w1_reflected_control_all", "n"), (fb["W1"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "w1_reflected_control_all", "est_mag"), (fb["W1"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "w1_reflected_control_all", "se_mag"), (fb["W1"]["se"], 1e-6)),
        (("within_object_wise_gaia_dr4", "w1_reflected_control_all", "z"), (fb["W1"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "w2_mixed_all", "n"), (fb["W2"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "w2_mixed_all", "est_mag"), (fb["W2"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "w2_mixed_all", "se_mag"), (fb["W2"]["se"], 1e-6)),
        (("within_object_wise_gaia_dr4", "w2_mixed_all", "z"), (fb["W2"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "common_4band_subset", "n"), (fbc["W1"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "common_4band_subset", "w1_z"), (fbc["W1"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "common_4band_subset", "w2_z"), (fbc["W2"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "common_4band_subset", "w3_z"), (fbc["W3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "common_4band_subset", "w4_z"), (fbc["W4"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "prograde_w3_z"), (pr["dw3"]["prograde"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "retrograde_w3_z"), (pr["dw3"]["retrograde"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "alternate_pole_n672_dw3_mag"), (p1["alternate_pole_sensitivity"]["dw3"]["est"], 1e-6)),
        (("within_object_wise_gaia_dr4", "flags_eq_0_comparator_agree"), (f"{fl0['n_agree']}/{fl0['n']} ({100.0*fl0['agree_frac']:.2f}%)", None)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "n"), (cb["control_slow_gt_300h"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "dw3_z"), (cb["control_slow_gt_300h"]["dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "dlnS_z"), (cb["control_slow_gt_300h"]["dlnS"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "ext_comparator"), (f"{sl_comp['n_agree']}/{sl_comp['n']} ({100.0*sl_comp['agree_frac']:.2f}%)", None)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "in_comparator"), (sl_aud["n_in_frozen_comparator_of_719"], 0)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "direct_dh_match"), (sl_aud["direct_dh_matched"], 0)),
        (("within_object_wise_gaia_dr4", "slow_gt_300h_endpoint", "direct_dh_period_1pct"), (sl_aud["direct_dh_period_agree_1pct"], 0)),
        (("within_object_wise_gaia_dr4", "low_projection_control_0_20deg", "n"), (cb["control_low_proj_lt_20deg"]["n"], 0)),
        (("within_object_wise_gaia_dr4", "low_projection_control_0_20deg", "dw3_z"), (cb["control_low_proj_lt_20deg"]["dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "low_projection_control_0_20deg", "dw4_z"), (cb["control_low_proj_lt_20deg"]["dw4"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "low_projection_control_0_20deg", "full_geom_consistent_n"), (lp["n_full_geom_consistent"], 0)),
        (("within_object_wise_gaia_dr4", "low_projection_control_0_20deg", "full_geom_consistent_dw3_z"), (lp["full_geom_consistent_dw3"]["z"], 1e-3)),
        (("within_object_wise_gaia_dr4", "exact_sin_beta_flux_law_rejected", "W3_chi2_4dof"), (sb["W3"]["chi2_4dof"], 1e-2)),
        (("within_object_wise_gaia_dr4", "exact_sin_beta_flux_law_rejected", "W3_p"), (sb["W3"]["p_value"], 1e-6)),
        (("within_object_wise_gaia_dr4", "exact_sin_beta_flux_law_rejected", "W4_chi2_4dof"), (sb["W4"]["chi2_4dof"], 1e-2)),
        (("within_object_wise_gaia_dr4", "exact_sin_beta_flux_law_rejected", "W4_p"), (sb["W4"]["p_value"], 1e-6)),

        # --- Illustrative TPM & Yarkovsky (withdrawn from E2) ---
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "certification_scope"), (tpm["certification_scope"], None)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "solver"), (_derive_tpm_solver_summary(tpm), None)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "within_bin_w3_w4_hc1_corr_range", 0), (tpm["within_bin_w3_w4_hc1_corr_range"][0], 1e-4)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "within_bin_w3_w4_hc1_corr_range", 1), (tpm["within_bin_w3_w4_hc1_corr_range"][1], 1e-4)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "global_max_equation_residual_240x48"), (tpm["solver_fine_240x48"]["max_equation_residual"], 1e-15)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "global_max_equation_residual_120x24"), (tpm["solver_coarse_120x24"]["max_equation_residual"], 1e-15)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "grid_refinement_max_abs_diff_240x48_vs_120x24", "dW3_mag"), (tpm_g["max_abs_diff_dW3_mag"], 1e-7)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "grid_refinement_max_abs_diff_240x48_vs_120x24", "dW4_mag"), (tpm_g["max_abs_diff_dW4_mag"], 1e-7)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "grid_refinement_max_abs_diff_240x48_vs_120x24", "dlnT"), (tpm_g["max_abs_diff_dlnT"], 1e-7)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "exact_phase_20deg_gamma_flux_cov2x2_SI"), (tpm_f["gamma_flux_cov2x2_SI"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "exact_phase_20deg_chi2_cov2x2_13dof"), (tpm_f["chi2_flux_cov2x2_13dof"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "exact_phase_20deg_gamma_color_SI"), (tpm_f["gamma_color_SI"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "exact_phase_20deg_chi2_color_6dof"), (tpm_f["chi2_color_6dof"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "dlon_20deg_benchmark_gamma_flux_diag_SI"), (tpm_d["gamma_flux_diag_ref_SI"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "dlon_20deg_benchmark_gamma_color_SI"), (tpm_d["gamma_color_SI"], 1e-2)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "yarkovsky_direct_theta_ss_10km_max_au_per_myr", 0), (yark[0]["dadt_max_au_per_myr"], 1e-8)),
        (("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "yarkovsky_direct_theta_ss_10km_max_au_per_myr", 1), (yark[1]["dadt_max_au_per_myr"], 1e-8)),

        # --- Disjoint single-side cross-section ---
        (("cross_section_single_side", "n_primary"), (cs["n_primary_single_side"], 0)),
        (("cross_section_single_side", "interaction_2x2_pct"), (cs["subgroups_2x2"]["full_single_side"]["est_pct"], 1e-4)),
        (("cross_section_single_side", "interaction_2x2_se_pct"), (cs["subgroups_2x2"]["full_single_side"]["se_pct"], 1e-4)),
        (("cross_section_single_side", "interaction_2x2_z"), (cs["subgroups_2x2"]["full_single_side"]["z"], 1e-3)),
        (("cross_section_single_side", "perm_10000_exceed"), (cs["permutation_null_10000"]["exceed_count"], 0)),
        (("cross_section_single_side", "ols_covariates_pct"), (cs["ols_covariates"]["est_pct"], 1e-4)),
        (("cross_section_single_side", "ols_covariates_z"), (cs["ols_covariates"]["z"], 1e-3)),
        (("cross_section_single_side", "ols_lon_harmonics_pct"), (cs["ols_plus_lon_harmonics_and_prog_x_lon"]["est_pct"], 1e-4)),
        (("cross_section_single_side", "ols_lon_harmonics_z"), (cs["ols_plus_lon_harmonics_and_prog_x_lon"]["z"], 1e-3)),
    ]

    expected_leaves = {}
    for path_tuple, spec in spec_entries:
        if path_tuple in expected_leaves:
            raise AssertionError(f"Duplicate declared spec tuple path: {path_tuple!r}")
        expected_leaves[path_tuple] = spec

    # Enforce exact closed tuple-path leaf map equality (never joins with '.' or drops empty keys; fails closed on ANY unlisted or missing leaf!)
    actual_leaves = _collect_leaf_map(hm)
    actual_paths = set(actual_leaves.keys())
    declared_paths = set(expected_leaves.keys())
    unlisted = sorted(actual_paths - declared_paths, key=_path_sort_key)
    if unlisted:
        raise AssertionError(f"Unlisted leaf path(s) in VERDICT.json headline_metrics: {unlisted}")
    missing = sorted(declared_paths - actual_paths, key=_path_sort_key)
    if missing:
        raise AssertionError(f"Missing declared leaf path(s) in VERDICT.json headline_metrics: {missing}")

    # Belt-and-suspenders key hygiene check across entire in-memory VERDICT.json object
    _assert_no_empty_or_untrimmed_keys(vd)

    # Verify list containers stay JSON lists (prevent dict {"0": ..., "1": ...} spoofing)
    tpm_hm = hm["tpm_and_yarkovsky_illustrative_diagnostic_not_e2"]
    for list_k in ("within_bin_w3_w4_hc1_corr_range", "yarkovsky_direct_theta_ss_10km_max_au_per_myr"):
        if type(tpm_hm[list_k]) is not list or len(tpm_hm[list_k]) != 2:
            raise AssertionError(f"VERDICT.json type mismatch on headline_metrics {('tpm_and_yarkovsky_illustrative_diagnostic_not_e2', list_k)!r}: expected 2-element list")

    # Check every specified tuple path with STRICT Python/JSON type equality BEFORE value comparison
    for path, (exp, tol) in expected_leaves.items():
        got = actual_leaves[path]
        got_nested = _get_nested(hm, path)
        if got is not got_nested:
            raise AssertionError(f"Internal path resolution inconsistency for {path!r}")
        if tol is None:
            if type(got) is not type(exp):
                raise AssertionError(
                    f"VERDICT.json type mismatch on headline_metrics {path!r}: "
                    f"got {type(got).__name__} ({got!r}), expected {type(exp).__name__} ({exp!r})"
                )
            if got != exp:
                raise AssertionError(f"VERDICT.json mismatch on headline_metrics {path!r}: got {got!r}, expected {exp!r}")
        elif tol == 0:
            if type(exp) is not int or type(got) is not int:
                raise AssertionError(
                    f"VERDICT.json type mismatch on headline_metrics {path!r}: "
                    f"got {type(got).__name__} ({got!r}), expected int ({exp!r})"
                )
            if got != exp:
                raise AssertionError(f"VERDICT.json exact integer mismatch on headline_metrics {path!r}: got {got!r}, expected {exp!r}")
        else:
            exp_f = float(exp)
            if type(got) is not float or not math.isfinite(got):
                raise AssertionError(
                    f"VERDICT.json type mismatch on headline_metrics {path!r}: "
                    f"got {type(got).__name__} ({got!r}), expected finite float ({exp_f!r})"
                )
            if abs(got - exp_f) > tol:
                raise AssertionError(f"VERDICT.json numerical mismatch on headline_metrics {path!r}: got {got!r}, expected {exp_f!r} (tol={tol})")

    return len(expected_leaves)


def check_raw_to_derived_semantics(bundle_dir, data_dir):
    """Independent raw-to-derived semantic parity audit (catches SHA256-resealed forgery, VERDICT mismatch, and ID corruption)."""
    summary_path = os.path.join(bundle_dir, "outputs", "results_summary.json")
    js = load_strict_json(summary_path)

    n_rows, n_unique, by_num = validate_input_bijections(data_dir)

    n_pairs_prim = 0
    n_single_prim = 0
    for num, dmap in by_num.items():
        if 1 in dmap and -1 in dmap:
            p, m = dmap[1], dmap[-1]
            if int(p["n_frames"]) >= 4 and int(m["n_frames"]) >= 4:
                if float(p["pole_lat"]) > 30.0 and abs(float(p["spin_period"])) < 60.0:
                    n_pairs_prim += 1
        elif len(dmap) == 1:
            e = next(iter(dmap.values()))
            if int(e["n_frames"]) >= 4 and float(e["pole_lat"]) > 30.0 and abs(float(e["spin_period"])) < 60.0 and e["amag_mean"] != "":
                n_single_prim += 1

    if js["within_object_pairs"]["primary_N1613"]["n_primary"] != n_pairs_prim:
        raise AssertionError(f"Semantic mismatch: raw pairs={n_pairs_prim} vs JSON={js['within_object_pairs']['primary_N1613']['n_primary']}")
    if js["cross_section_single_side"]["n_primary_single_side"] != n_single_prim:
        raise AssertionError(f"Semantic mismatch: raw singles={n_single_prim} vs JSON={js['cross_section_single_side']['n_primary_single_side']}")

    # Fast-fail VERDICT.json parity check against sealed summary BEFORE heavy recomputation
    vpath = os.path.join(bundle_dir, "VERDICT.json")
    vd = load_strict_json(vpath) if os.path.exists(vpath) else None
    n_vchecks = 0
    if vd is not None:
        n_vchecks = check_verdict_parity(vd, js)

    # Live uncached recomputation parity check against EVERY key & type in outputs/results_summary.json
    sys.path.insert(0, BUNDLE_DIR)
    import reproduce_all as ra
    with tempfile.TemporaryDirectory(prefix="f86_v5_sem_") as tmp:
        fresh = ra.run_pipeline(data_dir, tmp, skip_figures=True)

    if not _strict_json_equal(js, fresh):
        raise AssertionError("Semantic parity failure: sealed outputs/results_summary.json diverges (value or JSON type) from live recomputation!")
    if not fresh["tpm_and_yarkovsky_illustrative_diagnostic"]["grid_stability_within_tolerance"]:
        raise AssertionError("TPM grid_stability_within_tolerance failed!")
    if not fresh["dynamic_verdict"]["all_core_criteria_passed"]:
        raise AssertionError("dynamic_verdict.all_core_criteria_passed is False!")
    if vd is not None:
        n_vchecks = check_verdict_parity(vd, fresh)

    print(
        f"[SEMANTICS] PASS: {n_rows} raw rows ({n_unique} canonical 1-to-1 signed 64-bit int IDs), "
        f"N_pairs={n_pairs_prim}, N_single={n_single_prim}, full results_summary.json live parity exact, "
        f"{n_vchecks}/{n_vchecks} VERDICT.json headline metrics verified."
    )


def _poisoned_env():
    env = os.environ.copy()
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["PYTHONHASHSEED"] = "0"
    env["HTTP_PROXY"] = "http://127.0.0.1:9"
    env["HTTPS_PROXY"] = "http://127.0.0.1:9"
    env["ALL_PROXY"] = "http://127.0.0.1:9"
    env["NO_PROXY"] = ""
    return env


def run_cold_replay(out_dir, label):
    cmd = [
        sys.executable, "-B", "-W", "error::RuntimeWarning",
        REPRO_SCRIPT,
        "--data-dir", DATA_DIR,
        "--out-dir", out_dir,
    ]
    proc = subprocess.run(cmd, env=_poisoned_env(), capture_output=True, text=True)
    if proc.returncode != 0 or proc.stderr.strip() != "":
        raise RuntimeError(
            f"{label} FAILED (rc={proc.returncode}, stderr_len={len(proc.stderr)}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    digests = {}
    for rel in GENERATED_RELPATHS:
        full = os.path.join(out_dir, rel)
        if not os.path.exists(full):
            raise FileNotFoundError(f"{label} did not produce {rel}")
        digests[rel] = sha256_file(full)
    print(f"[{label}] PASS (rc=0, 0 B stderr, 0 RuntimeWarnings, {len(digests)} outputs hashed)")
    return digests


def _stage_isolated_bundle_copy(dst_root):
    """Copy bundle into dst_root/bundle and sync top-level narratives into dst_root for real CLI mutation tests."""
    b_dst = os.path.join(dst_root, "bundle")
    shutil.copytree(BUNDLE_DIR, b_dst)
    for rel in BOUND_NARRATIVE_RELPATHS:
        shutil.copy2(os.path.join(b_dst, rel), os.path.join(dst_root, rel))
    return b_dst


def run_tamper_tests():
    if os.environ.get("_FRONT86_TAMPER_SUBPROC") == "1":
        raise AssertionError("Tamper subprocess unexpectedly passed verification and reached tamper suite!")

    with tempfile.TemporaryDirectory(prefix="front86_v5_tamper_") as tmp:
        env = _poisoned_env()

        # T1-T4: CLI subprocess negative tests MUST exit nonzero (rc != 0) with FAILED_DYNAMIC_ACCEPTANCE_CRITERIA!
        for tname, flag in [
            ("T1: CLI Spin-sign flip", ["--tamper-flip-spins"]),
            ("T2: CLI Spin-sign shuffle", ["--tamper-shuffle-seed", "42"]),
            ("T3: CLI Zero-lag null", ["--tamper-zero-lag"]),
            ("T4: CLI NEOWISE V2.0 unswap", ["--tamper-unswap-neowise"]),
        ]:
            tout = os.path.join(tmp, tname.split(":")[0].lower())
            cmd = [sys.executable, "-B", "-W", "error::RuntimeWarning", REPRO_SCRIPT,
                   "--data-dir", DATA_DIR, "--out-dir", tout, "--skip-figures"] + flag
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
            assert proc.returncode != 0, f"{tname} FAIL: CLI returned 0 despite tamper!"
            assert proc.stderr.strip() == "", f"{tname} unexpected stderr: {proc.stderr}"
            assert "FAILED_DYNAMIC_ACCEPTANCE_CRITERIA" in proc.stdout, f"{tname} missing FAILED status in stdout!"
            print(f"[TAMPER {tname}] PASS (CLI rc={proc.returncode}, 0 B stderr, FAILED_DYNAMIC_ACCEPTANCE_CRITERIA)")

        # T5: 1-byte manifest corruption
        t5 = os.path.join(tmp, "t5")
        os.makedirs(os.path.join(t5, "outputs"), exist_ok=True)
        dst5 = os.path.join(t5, "outputs", "results_summary.json")
        shutil.copy2(os.path.join(BUNDLE_DIR, "outputs", "results_summary.json"), dst5)
        with open(os.path.join(t5, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fp:
            fp.write(f"{sha256_file(dst5)}  outputs/results_summary.json\n")
        raw = bytearray(open(dst5, "rb").read())
        raw[0] = ord(" ") if raw[0] != ord(" ") else ord("{")
        open(dst5, "wb").write(raw)
        caught5 = False
        try:
            verify_manifest(t5, require_bound_narratives=False)
        except AssertionError:
            caught5 = True
        assert caught5, "T5 FAIL: 1-byte corruption escaped manifest verification!"
        print("[TAMPER T5: 1-byte manifest corruption] PASS (caught by SHA256SUMS)")

        # T6: SHA256-resealed semantic forgery
        t6 = os.path.join(tmp, "t6")
        os.makedirs(os.path.join(t6, "outputs"), exist_ok=True)
        dst6 = os.path.join(t6, "outputs", "results_summary.json")
        forged = json.load(open(os.path.join(BUNDLE_DIR, "outputs", "results_summary.json"), encoding="utf-8"))
        forged["within_object_pairs"]["primary_N1613"]["dw3"]["est"] = -0.333000
        with open(dst6, "w", encoding="utf-8", newline="\n") as fp:
            json.dump(forged, fp, indent=2, sort_keys=True)
        with open(os.path.join(t6, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fp:
            fp.write(f"{sha256_file(dst6)}  outputs/results_summary.json\n")
        verify_manifest(t6, require_bound_narratives=False)
        caught6 = False
        try:
            check_raw_to_derived_semantics(t6, DATA_DIR)
        except AssertionError:
            caught6 = True
        assert caught6, "T6 FAIL: SHA256-resealed semantic forgery escaped!"
        print("[TAMPER T6: SHA256-resealed semantic forgery] PASS (manifest passed, raw-to-derived audit caught forgery)")

        # T7: Non-RFC8259 NaN JSON and U+2014 / U+2013 dash injection
        t7a = os.path.join(tmp, "t7a")
        os.makedirs(t7a, exist_ok=True)
        open(os.path.join(t7a, "bad.json"), "w", encoding="utf-8").write('{"x": NaN}\n')
        caught7a = False
        try:
            check_strict_json_and_dashes(t7a)
        except ValueError:
            caught7a = True
        assert caught7a, "T7a FAIL: NaN JSON escaped RFC 8259 check!"
        t7b = os.path.join(tmp, "t7b")
        os.makedirs(t7b, exist_ok=True)
        open(os.path.join(t7b, "bad.md"), "w", encoding="utf-8").write("Bad dash \u2014 here\n")
        caught7b = False
        try:
            check_strict_json_and_dashes(t7b)
        except AssertionError:
            caught7b = True
        assert caught7b, "T7b FAIL: U+2014 dash escaped dash audit!"
        print("[TAMPER T7: NaN JSON + U+2014 dash injection] PASS (both caught loudly)")

        # T8 (ASTRA R1 ESCAPE PROBE #1): Inject untracked nested data/SHA256SUMS.txt + duplicate path entry!
        t8 = os.path.join(tmp, "t8")
        os.makedirs(os.path.join(t8, "data"), exist_ok=True)
        os.makedirs(os.path.join(t8, "outputs"), exist_ok=True)
        dst8 = os.path.join(t8, "outputs", "results_summary.json")
        shutil.copy2(os.path.join(BUNDLE_DIR, "outputs", "results_summary.json"), dst8)
        d8 = sha256_file(dst8)
        with open(os.path.join(t8, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fp:
            fp.write(f"{d8}  outputs/results_summary.json\n")
        open(os.path.join(t8, "data", "SHA256SUMS.txt"), "w", encoding="utf-8").write("injected\n")
        caught8a = False
        try:
            verify_manifest(t8, require_bound_narratives=False)
        except AssertionError:
            caught8a = True
        assert caught8a, "T8a FAIL: nested data/SHA256SUMS.txt escaped zero-exemption manifest check!"
        os.remove(os.path.join(t8, "data", "SHA256SUMS.txt"))
        with open(os.path.join(t8, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fp:
            fp.write(f"{'0'*64}  outputs/results_summary.json\n")
            fp.write(f"{d8}  outputs/results_summary.json\n")
        caught8b = False
        try:
            verify_manifest(t8, require_bound_narratives=False)
        except AssertionError:
            caught8b = True
        assert caught8b, "T8b FAIL: duplicate relative path in SHA256SUMS.txt escaped!"
        print("[TAMPER T8 (Astra R1 Probe #1): nested data/SHA256SUMS.txt + duplicate manifest path] PASS (both rejected)")

        # T9 (ASTRA R1 ESCAPE PROBE #2): Swap asteroid 73 side=-1 source_id (-4284966566 -> 82's -4284966476)!
        t9_data = os.path.join(tmp, "t9_data")
        shutil.copytree(DATA_DIR, t9_data)
        ep_path = os.path.join(t9_data, "wise_gaia_epoch_aggregates.csv")
        lines = open(ep_path, "r", encoding="utf-8").readlines()
        mutated = False
        for i, ln in enumerate(lines):
            if ln.startswith("73,-4284966566,-1,"):
                lines[i] = ln.replace("73,-4284966566,-1,", "73,-4284966476,-1,", 1)
                mutated = True
                break
        assert mutated, "T9 setup error: could not locate asteroid 73 side -1 row!"
        open(ep_path, "w", encoding="utf-8", newline="\n").writelines(lines)
        caught9 = False
        try:
            validate_input_bijections(t9_data)
        except AssertionError:
            caught9 = True
        assert caught9, "T9 FAIL: asteroid 73/82 source_id swap escaped bijection validator!"
        print("[TAMPER T9 (Astra R1 Probe #2): asteroid 73/82 source_id swap] PASS (rejected by strict 1-to-1 bijection check)")

        # T10: Untracked __pycache__ artifact inside bundle
        t10 = os.path.join(tmp, "t10")
        os.makedirs(os.path.join(t10, "__pycache__"), exist_ok=True)
        os.makedirs(os.path.join(t10, "outputs"), exist_ok=True)
        dst10 = os.path.join(t10, "outputs", "results_summary.json")
        shutil.copy2(os.path.join(BUNDLE_DIR, "outputs", "results_summary.json"), dst10)
        with open(os.path.join(t10, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fp:
            fp.write(f"{sha256_file(dst10)}  outputs/results_summary.json\n")
        open(os.path.join(t10, "__pycache__", "stray.pyc"), "wb").write(b"\x00\x01\x02")
        caught10 = False
        try:
            verify_manifest(t10, require_bound_narratives=False)
        except AssertionError:
            caught10 = True
        assert caught10, "T10 FAIL: __pycache__/stray.pyc escaped zero-exemption manifest check!"
        print("[TAMPER T10: untracked __pycache__ injection] PASS (rejected by zero-exemption manifest check)")

        # T11 (ASTRA R2 ESCAPE PROBE #1): Locally resealed W4 sign flip in BOTH VERDICT.json copies -> CLI MUST reject rc=1!
        t11_root = os.path.join(tmp, "t11_root")
        t11_bundle = _stage_isolated_bundle_copy(t11_root)
        for v_p in (os.path.join(t11_bundle, "VERDICT.json"), os.path.join(t11_root, "VERDICT.json")):
            vd_mut = json.load(open(v_p, "r", encoding="utf-8"))
            orig_w4 = vd_mut["headline_metrics"]["within_object_wise_gaia_dr4"]["dw4_mag"]
            vd_mut["headline_metrics"]["within_object_wise_gaia_dr4"]["dw4_mag"] = abs(orig_w4)
            with open(v_p, "w", encoding="utf-8", newline="\n") as fp:
                json.dump(vd_mut, fp, indent=2)
                fp.write("\n")
        write_manifest(t11_bundle, quiet=True)
        env_sub = env.copy()
        env_sub["_FRONT86_TAMPER_SUBPROC"] = "1"
        proc11 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t11_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc11.returncode == 1, f"T11 FAIL: locally resealed VERDICT W4 sign flip returned rc={proc11.returncode}!"
        assert "[MANIFEST] PASS" in proc11.stdout and "[NARRATIVE_SYNC] PASS" in proc11.stdout, f"T11 setup unexpected stdout:\n{proc11.stdout}"
        assert "dw4_mag" in proc11.stderr, f"T11 failed for wrong reason:\n{proc11.stderr}"
        print("[TAMPER T11 (Astra R2 Probe #1): locally resealed VERDICT.json W4 sign flip] PASS (CLI rc=1, caught dw4_mag mismatch)")

        # T12 (ASTRA R2 ESCAPE PROBE #2 + R4 STANDALONE GENERATOR LOCK): Locally resealed leading-zero duplicate numeric Gaia ID
        # -04284966566 on asteroid 82 -> BOTH verify_offline.py (rc=1) AND standalone reproduce_all.py (rc=1) MUST reject before replay!
        t12_root = os.path.join(tmp, "t12_root")
        t12_bundle = _stage_isolated_bundle_copy(t12_root)
        for csv_rel in ("data/wise_gaia_epoch_aggregates.csv", "data/gaia_dh_spin_agreement.csv"):
            cpath = os.path.join(t12_bundle, csv_rel)
            txt = open(cpath, "r", encoding="utf-8").read()
            assert "82,-4284966476," in txt, f"T12 setup error: missing 82,-4284966476, in {csv_rel}"
            txt = txt.replace("82,-4284966476,", "82,-04284966566,", 1)
            open(cpath, "w", encoding="utf-8", newline="\n").write(txt)
        write_manifest(t12_bundle, quiet=True)
        proc12 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t12_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc12.returncode == 1, f"T12 FAIL: locally resealed leading-zero numeric ID collision returned rc={proc12.returncode}!"
        assert "[MANIFEST] PASS" in proc12.stdout and "[NARRATIVE_SYNC] PASS" in proc12.stdout, f"T12 setup unexpected stdout:\n{proc12.stdout}"
        assert "[SEMANTICS] PASS" not in proc12.stdout and "[COLD_REPLAY_1]" not in proc12.stdout, f"T12 FAIL: verifier did not fail before science replay!\n{proc12.stdout}"
        assert "source_id" in proc12.stderr, f"T12 failed for wrong reason:\n{proc12.stderr}"
        # T12-repro: Standalone reproduce_all.py MUST also exit rc=1 immediately on the leading-zero Gaia ID mutation!
        t12_repro_out = os.path.join(tmp, "t12_repro_out")
        proc12_repro = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t12_bundle, "reproduce_all.py"),
             "--data-dir", os.path.join(t12_bundle, "data"), "--out-dir", t12_repro_out, "--skip-figures"],
            env=env, capture_output=True, text=True,
        )
        assert proc12_repro.returncode == 1, f"T12-repro FAIL: standalone reproduce_all.py returned rc={proc12_repro.returncode} on leading-zero source_id!"
        assert "source_id" in proc12_repro.stderr, f"T12-repro failed for wrong reason:\n{proc12_repro.stderr}"
        assert not os.path.exists(os.path.join(t12_repro_out, "outputs", "results_summary.json")), "T12-repro FAIL: generator wrote outputs despite invalid source_id!"
        # T12b: Also verify exact canonical duplicate integer (-4284966566) on single-row asteroid 82 across both tables is rejected by verifier AND standalone generator!
        t12b_data = os.path.join(tmp, "t12b_data")
        shutil.copytree(DATA_DIR, t12b_data)
        for fn in ("wise_gaia_epoch_aggregates.csv", "gaia_dh_spin_agreement.csv"):
            cpath = os.path.join(t12b_data, fn)
            txt = open(cpath, "r", encoding="utf-8").read().replace("82,-4284966476,", "82,-4284966566,", 1)
            open(cpath, "w", encoding="utf-8", newline="\n").write(txt)
        caught12b = False
        try:
            validate_input_bijections(t12b_data)
        except AssertionError:
            caught12b = True
        assert caught12b, "T12b FAIL: canonical duplicate integer source_id across asteroids 73 and 82 escaped!"
        t12b_repro_out = os.path.join(tmp, "t12b_repro_out")
        proc12b_repro = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t12_bundle, "reproduce_all.py"),
             "--data-dir", t12b_data, "--out-dir", t12b_repro_out, "--skip-figures"],
            env=env, capture_output=True, text=True,
        )
        assert proc12b_repro.returncode == 1, f"T12b-repro FAIL: standalone reproduce_all.py returned rc={proc12b_repro.returncode} on canonical duplicate source_id!"
        assert "source_id" in proc12b_repro.stderr, f"T12b-repro failed for wrong reason:\n{proc12b_repro.stderr}"
        print("[TAMPER T12 (Astra R2 Probe #2 + R4 Generator Lock): -04284966566 leading-zero & canonical duplicate ID collision on 82] PASS (verifier rc=1 + standalone reproduce_all.py rc=1 before replay)")

        # T13 (ASTRA R3 ESCAPE PROBE #1 / Section 1.4A verbatim): Append duplicate source_id column to
        # data/gaia_dh_spin_agreement.csv ONLY, with conflicting valid canonical ID of 82 (-4284966476)
        # in the first source_id column of asteroid 73, locally reseal -> CLI MUST reject rc=1 BEFORE replay!
        t13_root = os.path.join(tmp, "t13_root")
        t13_bundle = _stage_isolated_bundle_copy(t13_root)
        t13_dh = os.path.join(t13_bundle, "data", "gaia_dh_spin_agreement.csv")
        with open(t13_dh, newline="", encoding="utf-8") as f:
            dh_rows = list(csv.reader(f))
        assert dh_rows[0][0] == "number_mp" and dh_rows[0][1] == "source_id", "T13 setup error: unexpected header"
        new_rows = [dh_rows[0] + ["source_id"]]
        mut73 = False
        for row in dh_rows[1:]:
            orig_sid = row[1]
            r2 = list(row) + [orig_sid]
            if r2[0] == "73":
                assert orig_sid == "-4284966566", f"T13 setup error: unexpected 73 sid {orig_sid!r}"
                r2[1] = "-4284966476"
                mut73 = True
            new_rows.append(r2)
        assert mut73, "T13 setup error: asteroid 73 not found in gaia_dh_spin_agreement.csv"
        with open(t13_dh, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(new_rows)
        write_manifest(t13_bundle, quiet=True)
        proc13 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t13_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc13.returncode == 1, f"T13 FAIL: duplicate source_id column returned rc={proc13.returncode}!"
        assert "[MANIFEST] PASS" in proc13.stdout and "[NARRATIVE_SYNC] PASS" in proc13.stdout, f"T13 setup unexpected stdout:\n{proc13.stdout}"
        assert "[SEMANTICS] PASS" not in proc13.stdout and "[COLD_REPLAY_1]" not in proc13.stdout, f"T13 FAIL: did not fail before science replay!\n{proc13.stdout}"
        assert "duplicate column" in proc13.stderr.lower() and "source_id" in proc13.stderr, f"T13 failed for wrong reason:\n{proc13.stderr}"
        # T13b: Confirm reproduce_all.py directly rejects the same duplicate-column CSV before any science replay!
        t13_out = os.path.join(tmp, "t13_repro_out")
        proc13b = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t13_bundle, "reproduce_all.py"),
             "--data-dir", os.path.join(t13_bundle, "data"), "--out-dir", t13_out, "--skip-figures"],
            env=env, capture_output=True, text=True,
        )
        assert proc13b.returncode == 1, f"T13b FAIL: reproduce_all.py returned rc={proc13b.returncode} on duplicate column!"
        assert "duplicate column" in proc13b.stderr.lower() and "source_id" in proc13b.stderr, f"T13b failed for wrong reason:\n{proc13b.stderr}"
        # T13c: Confirm ragged row width (extra field on row 2) is also rejected immediately by validate_csv_schema!
        t13_rag = os.path.join(tmp, "t13_ragged.csv")
        with open(t13_rag, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(dh_rows[0])
            w.writerow(dh_rows[1] + ["extra_field"])
        caught13c = False
        try:
            validate_csv_schema(t13_rag, required_cols=DATA_CSV_REQUIRED_COLS["gaia_dh_spin_agreement.csv"])
        except AssertionError as exc:
            caught13c = "width" in str(exc).lower()
        assert caught13c, "T13c FAIL: ragged CSV row width escaped validate_csv_schema!"
        print("[TAMPER T13 (Astra R3 Probe #1): duplicate source_id column + conflicting 73] PASS (verifier rc=1 + generator rc=1 before replay + ragged row rejected)")

        # T14 (ASTRA R3 ESCAPE PROBE #2 / Section 1.4B verbatim): Contradictory TPM solver description
        # in BOTH VERDICT.json copies ("fixed u=0.02 ... global residual = 1.6e-7"), locally resealed -> CLI MUST reject rc=1!
        t14_root = os.path.join(tmp, "t14_root")
        t14_bundle = _stage_isolated_bundle_copy(t14_root)
        for v_p in (os.path.join(t14_bundle, "VERDICT.json"), os.path.join(t14_root, "VERDICT.json")):
            vd_mut = json.load(open(v_p, "r", encoding="utf-8"))
            s_orig = vd_mut["headline_metrics"]["tpm_and_yarkovsky_illustrative_diagnostic_not_e2"]["solver"]
            s_bad = s_orig.replace("exact u=0", "fixed u=0.02").replace("global residual < 1e-12", "global residual = 1.6e-7")
            assert s_bad != s_orig, "T14 setup error: solver string replacement was a no-op"
            vd_mut["headline_metrics"]["tpm_and_yarkovsky_illustrative_diagnostic_not_e2"]["solver"] = s_bad
            with open(v_p, "w", encoding="utf-8", newline="\n") as fp:
                json.dump(vd_mut, fp, indent=2)
                fp.write("\n")
        write_manifest(t14_bundle, quiet=True)
        proc14 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t14_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc14.returncode == 1, f"T14 FAIL: contradictory TPM solver string returned rc={proc14.returncode}!"
        assert "[MANIFEST] PASS" in proc14.stdout and "[NARRATIVE_SYNC] PASS" in proc14.stdout, f"T14 setup unexpected stdout:\n{proc14.stdout}"
        assert "[SEMANTICS] PASS" not in proc14.stdout and "[COLD_REPLAY_1]" not in proc14.stdout, f"T14 FAIL: did not fail before science replay!\n{proc14.stdout}"
        assert repr(("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "solver")) in proc14.stderr, f"T14 failed for wrong reason:\n{proc14.stderr}"
        # T14b: Confirm ANY unlisted leaf (even a string leaf!) under headline_metrics fails closed!
        vd_extra = json.load(open(os.path.join(BUNDLE_DIR, "VERDICT.json"), "r", encoding="utf-8"))
        js_clean = json.load(open(os.path.join(BUNDLE_DIR, "outputs", "results_summary.json"), "r", encoding="utf-8"))
        vd_extra["headline_metrics"]["neowise_v2_archive_forensics"]["unlisted_string_assertion"] = "residual = 1e-3"
        caught14b = False
        try:
            check_verdict_parity(vd_extra, js_clean)
        except AssertionError as exc:
            caught14b = "unlisted" in str(exc).lower()
        assert caught14b, "T14b FAIL: unlisted string leaf under headline_metrics escaped closed schema check!"
        print("[TAMPER T14 (Astra R3 Probe #2): contradictory TPM solver string + unlisted string leaf] PASS (CLI rc=1 + closed 132/132 schema rejected)")

        # T15 (ASTRA R3 Strict JSON Type Equality): Replace boolean false with integer 0 in BOTH VERDICT.json copies,
        # locally reseal -> CLI MUST reject rc=1 with explicit type mismatch!
        t15_root = os.path.join(tmp, "t15_root")
        t15_bundle = _stage_isolated_bundle_copy(t15_root)
        for v_p in (os.path.join(t15_bundle, "VERDICT.json"), os.path.join(t15_root, "VERDICT.json")):
            vd_mut = json.load(open(v_p, "r", encoding="utf-8"))
            assert vd_mut["headline_metrics"]["neowise_v2_archive_forensics"]["bulk_automated_swapping_recommended"] is False
            vd_mut["headline_metrics"]["neowise_v2_archive_forensics"]["bulk_automated_swapping_recommended"] = 0
            with open(v_p, "w", encoding="utf-8", newline="\n") as fp:
                json.dump(vd_mut, fp, indent=2)
                fp.write("\n")
        write_manifest(t15_bundle, quiet=True)
        proc15 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t15_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc15.returncode == 1, f"T15 FAIL: integer 0 replacing boolean false returned rc={proc15.returncode}!"
        assert "[MANIFEST] PASS" in proc15.stdout and "[NARRATIVE_SYNC] PASS" in proc15.stdout, f"T15 setup unexpected stdout:\n{proc15.stdout}"
        assert "[SEMANTICS] PASS" not in proc15.stdout and "[COLD_REPLAY_1]" not in proc15.stdout, f"T15 FAIL: did not fail before science replay!\n{proc15.stdout}"
        assert "bulk_automated_swapping_recommended" in proc15.stderr and "type mismatch" in proc15.stderr.lower(), f"T15 failed for wrong reason:\n{proc15.stderr}"
        print("[TAMPER T15 (Astra R3 Type Lock): integer 0 replacing boolean false in VERDICT.json] PASS (CLI rc=1, strict JSON type mismatch rejected)")

        # T16 (ASTRA R4 DECISIVE COUNTEREXAMPLE VERBATIM): Insert empty-key wrapper around .solver inside
        # headline_metrics in BOTH VERDICT.json copies, locally reseal -> CLI MUST reject rc=1 BEFORE replay!
        # Also test direct in-memory tuple-path defense-in-depth, dot-containing key ("a.b") non-collision,
        # and whitespace-only/untrimmed JSON key rejection!
        t16_root = os.path.join(tmp, "t16_root")
        t16_bundle = _stage_isolated_bundle_copy(t16_root)
        r4_inject = '    "": {"tpm_and_yarkovsky_illustrative_diagnostic_not_e2": {"solver": "fixed u=0.02 and global residual = 1.6e-7"}},\n'
        for v_p in (os.path.join(t16_bundle, "VERDICT.json"), os.path.join(t16_root, "VERDICT.json")):
            raw_v = open(v_p, "r", encoding="utf-8").read()
            anchor = '  "headline_metrics": {\n'
            assert raw_v.count(anchor) == 1, f"T16 setup error: expected unique headline_metrics anchor in {v_p}"
            mut_v = raw_v.replace(anchor, anchor + r4_inject, 1)
            open(v_p, "w", encoding="utf-8", newline="\n").write(mut_v)
        write_manifest(t16_bundle, quiet=True)
        proc16 = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t16_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc16.returncode == 1, f"T16 FAIL: Astra R4 empty-key counterexample returned rc={proc16.returncode}!"
        assert "[MANIFEST] PASS" in proc16.stdout and "[NARRATIVE_SYNC] PASS" in proc16.stdout, f"T16 setup unexpected stdout:\n{proc16.stdout}"
        assert "[RFC8259+DASHES] PASS" not in proc16.stdout and "[SEMANTICS] PASS" not in proc16.stdout and "[COLD_REPLAY_1]" not in proc16.stdout, (
            f"T16 FAIL: did not reject empty JSON key before CSV/science replay!\n{proc16.stdout}"
        )
        assert "empty or untrimmed json key" in proc16.stderr.lower(), f"T16 failed for wrong reason:\n{proc16.stderr}"

        # T16b: Direct function-level check bypassing JSON parser: tuple paths MUST see 133 distinct leaves and reject!
        vd_r4_mem = load_strict_json(os.path.join(BUNDLE_DIR, "VERDICT.json"))
        vd_r4_mem["headline_metrics"][""] = {
            "tpm_and_yarkovsky_illustrative_diagnostic_not_e2": {"solver": "fixed u=0.02 and global residual = 1.6e-7"}
        }
        mem_leaves = _collect_leaf_map(vd_r4_mem["headline_metrics"])
        assert len(mem_leaves) == 133, f"T16b FAIL: expected 133 distinct leaf tuples, got {len(mem_leaves)}"
        assert ("", "tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "solver") in mem_leaves
        assert ("tpm_and_yarkovsky_illustrative_diagnostic_not_e2", "solver") in mem_leaves
        caught16b = False
        try:
            check_verdict_parity(vd_r4_mem, js_clean)
        except AssertionError as exc:
            caught16b = "unlisted" in str(exc).lower() and "('', 'tpm_and_yarkovsky_illustrative_diagnostic_not_e2', 'solver')" in str(exc)
        assert caught16b, "T16b FAIL: in-memory empty-key wrapper escaped tuple-path closed schema check!"

        # T16c: Dot-containing key ("a.b") collides with NOTHING in tuple paths AND fails closed on unpinned CLI reseal!
        dot_map = _collect_leaf_map({"a.b": 1, "a": {"b": 2}})
        assert dot_map == {("a.b",): 1, ("a", "b"): 2}, f"T16c FAIL: dot-key collision in tuple leaf map: {dot_map!r}"
        t16c_root = os.path.join(tmp, "t16c_root")
        t16c_bundle = _stage_isolated_bundle_copy(t16c_root)
        for v_p in (os.path.join(t16c_bundle, "VERDICT.json"), os.path.join(t16c_root, "VERDICT.json")):
            vd_dot = load_strict_json(v_p)
            vd_dot["headline_metrics"]["a.b"] = 1
            with open(v_p, "w", encoding="utf-8", newline="\n") as fp:
                json.dump(vd_dot, fp, indent=2)
                fp.write("\n")
        write_manifest(t16c_bundle, quiet=True)
        proc16c = subprocess.run(
            [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.join(t16c_bundle, "verify_offline.py")],
            env=env_sub, capture_output=True, text=True,
        )
        assert proc16c.returncode == 1, f"T16c FAIL: dot-containing key 'a.b' returned rc={proc16c.returncode}!"
        assert "[MANIFEST] PASS" in proc16c.stdout and "[RFC8259+DASHES] PASS" in proc16c.stdout, f"T16c setup unexpected stdout:\n{proc16c.stdout}"
        assert "[SEMANTICS] PASS" not in proc16c.stdout and "[COLD_REPLAY_1]" not in proc16c.stdout, f"T16c FAIL: did not reject before replay!\n{proc16c.stdout}"
        assert "unlisted" in proc16c.stderr.lower() and "('a.b',)" in proc16c.stderr, f"T16c failed for wrong reason:\n{proc16c.stderr}"

        # T16d: Whitespace-only and untrimmed JSON keys are rejected immediately across ALL JSON files!
        for idx_ws, bad_json in enumerate(('{"   ": 1}\n', '{" foo ": 1}\n')):
            t16_ws = os.path.join(tmp, f"t16_ws_{idx_ws}")
            os.makedirs(t16_ws, exist_ok=True)
            open(os.path.join(t16_ws, "bad_ws.json"), "w", encoding="utf-8").write(bad_json)
            caught_ws = False
            try:
                check_strict_json_and_dashes(t16_ws)
            except ValueError as exc:
                caught_ws = "empty or untrimmed json key" in str(exc).lower()
            assert caught_ws, f"T16d FAIL: whitespace/untrimmed JSON key escaped parser: {bad_json!r}"
        print("[TAMPER T16 (Astra R4 Counterexample): empty/whitespace JSON keys + tuple-path dot-key non-collision] PASS (CLI rc=1 before replay + 133-leaf tuple map + dot-key non-collision verified)")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Verify Front 86 offline bundle_p2_v5 with strict fail-closed manifest, strict non-empty trimmed JSON keys, "
            "raw CSV schema locks, canonical integer bijection checks (verifier & generator), closed 132/132 tuple-path "
            "VERDICT.json parity & strict type equality, dual cold replays, and 16 tamper tests. "
            "Trusted verification: python -B -W error::RuntimeWarning verify_offline.py --expected-manifest-sha256 <PIN>."
        )
    )
    parser.add_argument(
        "--seal", action="store_true",
        help="Build-time packaging only: write SHA256SUMS.txt (strictly prohibited together with --expected-manifest-sha256)",
    )
    parser.add_argument(
        "--expected-manifest-sha256", default=None,
        help="External SHA-256 pin for SHA256SUMS.txt verified before trusting the manifest (required for trusted certification)",
    )
    args = parser.parse_args()

    if args.seal and args.expected_manifest_sha256 is not None:
        raise AssertionError("Cannot combine --seal with --expected-manifest-sha256; local resealing is strictly separate from trusted pinned verification.")

    static_ast_audit()
    if args.seal:
        write_manifest(BUNDLE_DIR)

    verify_manifest(BUNDLE_DIR, expected_manifest_sha256=args.expected_manifest_sha256, require_bound_narratives=True)
    check_narrative_sync(BUNDLE_DIR, FRONT_DIR)
    check_strict_json_and_dashes(BUNDLE_DIR)
    validate_all_bundle_csvs(BUNDLE_DIR)
    check_raw_to_derived_semantics(BUNDLE_DIR, DATA_DIR)

    sealed_digests = {rel: sha256_file(os.path.join(BUNDLE_DIR, rel)) for rel in GENERATED_RELPATHS}
    with tempfile.TemporaryDirectory(prefix="front86_v5_cold_") as tmp:
        c1 = os.path.join(tmp, "cold_replay_1")
        c2 = os.path.join(tmp, "cold_replay_2")
        d1 = run_cold_replay(c1, "COLD_REPLAY_1")
        d2 = run_cold_replay(c2, "COLD_REPLAY_2")
        d_in = run_cold_replay(c1, "POPULATED_INSITU_REPLAY")
        for rel in GENERATED_RELPATHS:
            if not (d1[rel] == d2[rel] == d_in[rel] == sealed_digests[rel]):
                raise AssertionError(
                    f"Byte-identity mismatch on {rel}:\n"
                    f"  sealed = {sealed_digests[rel]}\n"
                    f"  cold1  = {d1[rel]}\n"
                    f"  cold2  = {d2[rel]}\n"
                    f"  insitu = {d_in[rel]}"
                )
        print(f"[REPLAY_IDENTITY] PASS: all {len(GENERATED_RELPATHS)} outputs 100% byte-identical across Cold1, Cold2, In-Situ, and Sealed bundle.")

    run_tamper_tests()
    print("\n=== FRONT 86 OFFLINE P2 v5 VERIFICATION: ALL CHECKS PASSED (16/16 TAMPER PROBES) ===")


if __name__ == "__main__":
    main()
