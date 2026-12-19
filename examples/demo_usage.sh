#!/usr/bin/env bash
set -e
python main.py -i data/habits.json -o data/output_process.json --mode process --category здоровье --as-of 2026-12-19
python main.py -i data/habits.json -o data/output_analyze.json --mode analyze --as-of 2026-12-19
python main.py -i data/habits.json -o data/output_stats.json --mode stats --verbose --as-of 2026-12-19
python -m unittest discover -s tests -v
