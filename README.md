# LnQM_DB (CSD 2026 update)

Pipeline for Lanthanide coordination compounds screening, mononuclear filtering,
and downstream quantum-chemical preparation.

## Data source

Cambridge Structural Database (CSD), release 2026.

## Repository layout

```
LnQM_workspace/
├── scripts/
│   ├── make_refcode_txts.py    # CSD substructure search -> raw refcode lists
│   ├── mononuclear.py          # molecule-level mononuclear filter (writes mononuclear.xlsx)
│   └── mono_recheck.py         # crystal-asymmetric-unit mononuclear filter (writes mono_crystal.xlsx,
│                               # monon_molecule.xlsx, and corrected_asymmetric_mono_<El>.txt)
├── data/
│   ├── mononuclear/
│   │   ├── corrected_asymmetric_mono_<El>.txt    # final mononuclear refcode lists (2026)
│   │   └── corrected_asymmetric_mono_2022_backup/  # 2022 release (legacy, for diff)
│   └── refcode_2026/
│       ├── refcode_<El>.txt    # raw hits from CSD substructure search (2026)
│       └── corrected_asymmetric_mono_<El>.txt    # mononuclear-filtered (2026)
└── logs/                       # runtime logs
```

## Element coverage

The pipeline processes all 14 stable lanthanides (atomic numbers 57-71):

La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu.

## Coverage (2026 vs 2022 release)

| Element | 2026 (raw / mono) | 2022 (mono) | growth |
|---------|-------------------|-------------|--------|
| La      | 4592 / 2847       | 2469        | +15.3% |
| Ce      | 3921 / 2409       | 1915        | +25.8% |
| Pr      | 2537 / 1471       | 1291        | +13.9% |
| Nd      | 4585 / 2734       | 2438        | +12.1% |
| Sm      | 4839 / 2857       | 2530        | +12.9% |
| Eu      | 7297 / 4100       | 3337        | +22.9% |
| Gd      | 5545 / 2778       | 2416        | +15.0% |
| Tb      | 5481 / 2818       | 2349        | +20.0% |
| Dy      | 7418 / 3530       | 2795        | +26.3% |
| Ho      | 2027 / 1019       |  879        | +15.9% |
| Er      | 3571 / 2015       | 1656        | +21.7% |
| Tm      |  913 /  555       |  471        | +17.8% |
| Yb      | 4629 / 2988       | 2561        | +16.7% |
| Lu      | 2009 / 1394       | 1150        | +21.2% |
| **Sum** | **118728 / 33515**| **28257**   | **+18.6%** |

## Requirements

- CSD Python API (`ccdc` package, conda env at `/home/thyellas/CCDC/ccdc-software/csd-python-api/miniconda`)
- pandas, openpyxl
- Local CSD installation (tested with CSD 2026 release)

## Notes

The previous GitHub README was a placeholder ("A pipeline for Ln compounds .cif data to quantum chemical calculations").
The workspace-local README referenced a CSD 2021 study. Both have been superseded by this 2026 update.