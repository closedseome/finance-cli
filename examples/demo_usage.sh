#!/usr/bin/env bash
set -euo pipefail

python3 main.py -i data/transactions.json -o data/output.json -m process --category продукты -v
python3 main.py -i data/transactions.json -o data/analyze.json -m analyze --min-amount 2000
python3 main.py -i data/transactions.json -o data/stats.json -m stats --start 2026-11-01 --end 2026-11-30
python3 main.py -i data/transactions.csv -o data/csv-stats.json -m stats
