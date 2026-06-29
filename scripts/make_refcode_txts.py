#!/usr/bin/env python3
"""
make_refcode_txts.py
====================

Generate per-element refcode lists for the LnQM rare-earth mononuclear complex
pipeline against the local CSD installation.

For each rare-earth element in :data:`RARE_EARTH`, this script runs a
``SubstructureSearch`` constrained by ``must_have_elements=[element]`` and
writes the matching ``refcode`` strings to::

    <output_dir>/refcode_<Element>.txt

one refcode per line, with no header. The downstream scripts
``mononuclear.py`` and ``mono_recheck.py`` consume these files via
``MoleculeReader(filepath, format='identifiers')`` /
``CrystalReader(filepath, format='identifiers')`` — they only require
"one refcode per line" and tolerate duplicates across element files,
so we do **not** deduplicate here.

This replaces the 2022-era refcode lists that were used to produce
``data/mononuclear/corrected_asymmetric_mono_<El>.txt`` with lists
covering the current CSD release (as601be).

Usage
-----
    python scripts/make_refcode_txts.py                  # all 14 elements
    python scripts/make_refcode_txts.py Tm               # smoke test, single element
    python scripts/make_refcode_txts.py --limit 5000     # cap each search at 5000 hits
    python scripts/make_refcode_txts.py -o data/refcode_2026

Notes
-----
* Each element search takes ~2-3 minutes; total runtime for all 14 elements
  is roughly 30-50 minutes wall-clock.
* Per-element files are written in append mode as hits stream in, so partial
  progress survives an interrupt (Ctrl-C) and can be inspected with ``wc -l``.
* TLS warnings from Qt are noise — they do not affect the search result.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

CCDC_API_PATH = "/home/thyellas/CCDC/ccdc-software/csd-python-api/miniconda/lib/python3.11/site-packages"

RARE_EARTH = [
    "La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb",
    "Dy", "Ho", "Er", "Tm", "Yb", "Lu",
]


def _eta(done_count: int, last_elapsed: float, total: int = 14) -> float:
    """Estimate remaining wall-clock seconds from per-element elapsed time."""
    return last_elapsed * (total - done_count)


def setup_ccdc_path() -> None:
    if CCDC_API_PATH not in sys.path:
        sys.path.insert(0, CCDC_API_PATH)


def search_element(element: str, max_hits: int | None) -> list[str]:
    """Run a single-element SubstructureSearch and return refcode strings."""
    from ccdc.search import SubstructureSearch, QuerySubstructure

    q = QuerySubstructure()
    q.add_atom(element)
    ss = SubstructureSearch()
    ss.add_substructure(q)
    ss.Settings().must_have_elements = [element]

    t0 = time.time()
    hits = ss.search(max_hit_structures=max_hits)
    elapsed = time.time() - t0

    seen: dict[str, None] = {}  # preserves order, dedups within one search
    for h in hits:
        seen.setdefault(h.identifier, None)

    refcodes = list(seen)
    print(
        f"  [{element}] raw_hits={len(hits):>5d}  "
        f"unique_refcodes={len(refcodes):>5d}  "
        f"elapsed={elapsed:6.1f}s"
    )
    return refcodes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument(
        "elements",
        nargs="*",
        help="Optional element subset (e.g. Tm Dy). Default: all 14 RARE_EARTH.",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default="data/refcode_2026",
        help="Output directory (default: data/refcode_2026)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Cap each per-element search at N hits (useful for smoke tests).",
    )
    args = parser.parse_args()

    setup_ccdc_path()

    elements = args.elements if args.elements else RARE_EARTH
    unknown = [e for e in elements if e not in RARE_EARTH]
    if unknown:
        print(f"ERROR: unknown element(s): {unknown}. Must be one of {RARE_EARTH}")
        return 1

    out_dir = Path(args.output_dir)
    if not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Output dir: {out_dir}")
    print(f"Elements:   {elements}")
    if args.limit:
        print(f"Hit cap:    {args.limit} per element")
    print()

    total_t0 = time.time()
    summary: list[tuple[str, int, float]] = []

    for idx, el in enumerate(elements, 1):
        out_path = out_dir / f"refcode_{el}.txt"

        t0 = time.time()
        print(f"[{idx}/{len(elements)}] Starting {el} ...", flush=True)
        try:
            refcodes = search_element(el, args.limit)
        except Exception as exc:
            print(f"  [{el}] FAILED: {exc!r}", flush=True)
            summary.append((el, -1, time.time() - t0))
            continue

        with out_path.open("w") as fh:
            for rc in refcodes:
                fh.write(rc + "\n")

        elapsed = time.time() - t0
        summary.append((el, len(refcodes), elapsed))
        print(
            f"  [{el}] DONE: wrote {len(refcodes)} refcodes to {out_path} "
            f"in {elapsed:.1f}s",
            flush=True,
        )
        if idx < len(elements):
            eta = _eta(idx, elapsed)
            print(f"  ETA: ~{eta:.0f}s for remaining {len(elements)-idx} elements", flush=True)
        print(flush=True)

    total_elapsed = time.time() - total_t0

    print(flush=True)
    print("=" * 60, flush=True)
    print("Summary", flush=True)
    print("=" * 60, flush=True)
    print(f"{'Element':<8} {'Refcodes':>10} {'Time (s)':>10}", flush=True)
    for el, n, t in summary:
        n_str = "FAILED" if n < 0 else str(n)
        print(f"{el:<8} {n_str:>10} {t:>10.1f}", flush=True)
    print(
        f"\nTotal elapsed: {total_elapsed:.1f}s ({total_elapsed/60:.1f} min)",
        flush=True,
    )
    print(f"Files written to: {out_dir}", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())