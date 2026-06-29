"""
download_cif.py
Downloads CIF files for CSD 2026 mononuclear lanthanide compounds.

Input:  data/refcode_2026/corrected_asymmetric_mono_<El>.txt
Output: data/refcode_2026/cif_files/<El>/<refcode>.cif
Resume: Reads skip_log (already-downloaded list) and resumes.
"""

from ccdc import io
from pathlib import Path
import time
import os

LIST_OF_ELEMENT = [
    'La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd',
    'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu',
]

WORKSPACE = Path('/home/thyellas/LnQM_workspace')
CSD_READER = io.EntryReader('csd')


def download_element(element: str, dry_run: bool = False):
    """
    Download CIF files for one lanthanide element.

    Writes to data/refcode_2026/cif_files/<element>/<refcode>.cif
    Logs skipped (already downloaded) entries to skip_log for resume.
    """
    src_file = WORKSPACE / 'data' / 'refcode_2026' / f'corrected_asymmetric_mono_{element}.txt'
    out_dir  = WORKSPACE / 'data' / 'refcode_2026' / 'cif_files' / element
    out_dir.mkdir(parents=True, exist_ok=True)

    # Build set of already-downloaded refcodes (for resume)
    already_done = set()
    skip_log = out_dir / 'downloaded_skip.log'
    if skip_log.exists():
        with skip_log.open() as f:
            for line in f:
                ref = line.strip()
                if ref:
                    already_done.add(ref)
        print(f'[{element}] Resume: {len(already_done)} already downloaded, will skip.')

    # Read refcodes to process
    with src_file.open() as f:
        refcodes = [r.strip() for r in f if r.strip()]

    total   = len(refcodes)
    success = 0
    skipped = 0
    failed  = 0
    failed_list = []

    start_time = time.time()
    print(f'[{element}] Total: {total}, Already done: {len(already_done)}.')

    with skip_log.open('a') as skip_f:
        for idx, refcode in enumerate(refcodes):
            if refcode in already_done:
                skipped += 1
                continue

            if dry_run:
                print(f'[{element}] [{idx+1}/{total}] DRY: {refcode}')
                success += 1
                continue

            try:
                crystal = CSD_READER.crystal(refcode)
                out_path = out_dir / f'{refcode}.cif'
                with io.CrystalWriter(str(out_path), format='cif') as w:
                    w.write(crystal)
                skip_f.write(refcode + '\n')
                skip_f.flush()
                success += 1
            except Exception as e:
                failed += 1
                failed_list.append((refcode, str(e)))
                print(f'[{element}] [{idx+1}/{total}] FAIL {refcode}: {e}')

            # Progress heartbeat every 100 entries
            if (idx + 1) % 100 == 0:
                elapsed = time.time() - start_time
                rate = (idx + 1 - skipped) / elapsed if elapsed > 0 else 0
                remain = (total - idx - 1) / rate if rate > 0 else 0
                print(f'[{element}] {idx+1}/{total} | '
                      f'success={success} skip={skipped} fail={failed} | '
                      f'rate={rate:.1f}/s elapsed={elapsed:.0f}s remain≈{remain:.0f}s')

    elapsed = time.time() - start_time
    print(f'[{element}] DONE. total={total} success={success} skip={skipped} fail={failed} '
          f'elapsed={elapsed:.0f}s')

    if failed_list:
        err_file = out_dir / 'failed_refcodes.txt'
        with err_file.open('w') as f:
            for ref, err in failed_list:
                f.write(f'{ref}\t{err}\n')
        print(f'[{element}] Failed entries written to {err_file}')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Download CIF files for Ln mononuclear compounds.')
    parser.add_argument('--element', default=None,
                        help='Single element to download, e.g. La. Default: all 14.')
    parser.add_argument('--dry-run', action='store_true',
                        help='List refcodes without downloading.')
    args = parser.parse_args()

    elements = [args.element] if args.element else LIST_OF_ELEMENT

    for el in elements:
        print(f'\n===== Starting {el} =====')
        download_element(el, dry_run=args.dry_run)
        print(f'===== Finished {el} =====\n')
