#!/usr/bin/env bash
# Download the first N read pairs of an SRA run into data/.
# Usage: ./download_data.sh [ACCESSION] [N_READS]
# Defaults: SRR26965672 (chicken PGC rep3), 20000 read pairs.
set -euo pipefail

ACCESSION="${1:-SRR26965672}"
N_READS="${2:-20000}"

mkdir -p data
cd data
fastq-dump -X "${N_READS}" --split-files "${ACCESSION}"
