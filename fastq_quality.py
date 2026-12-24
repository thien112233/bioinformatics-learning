#!/usr/bin/env python3
"""Compute per-read and overall quality statistics for a FASTQ file.

Reads plain or gzip-compressed FASTQ (Phred+33) and reports the number of
reads, total bases, mean read length, mean quality, and the fraction of
reads whose mean Phred score reaches a threshold.
"""

import argparse
import gzip
from statistics import mean

from Bio import SeqIO


def open_fastq(path):
    """Open a plain or gzip-compressed FASTQ file in text mode."""
    if path.endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path)


def mean_quality(record):
    """Return the mean Phred score of one read."""
    return mean(record.letter_annotations["phred_quality"])


def parse_args():
    parser = argparse.ArgumentParser(
        description="Per-read quality statistics for a FASTQ file."
    )
    parser.add_argument("fastq", help="input FASTQ file (.fastq or .fastq.gz)")
    parser.add_argument("--min-q", type=float, default=30.0,
                        help="mean Phred threshold for a 'good' read (default: 30)")
    return parser.parse_args()


def main():
    args = parse_args()

    read_means = []
    total_bases = 0

    with open_fastq(args.fastq) as handle:
        for record in SeqIO.parse(handle, "fastq"):
            read_means.append(mean_quality(record))
            total_bases += len(record)

    n_reads = len(read_means)
    if n_reads == 0:
        print("No reads found.")
        return

    good = sum(q >= args.min_q for q in read_means)
    print(f"Reads: {n_reads}")
    print(f"Total bases: {total_bases}")
    print(f"Mean read length: {total_bases / n_reads:.1f}")
    print(f"Mean read quality: {mean(read_means):.1f}")
    print(f"Reads with mean Q >= {args.min_q:g}: {good} ({good / n_reads * 100:.1f}%)")


if __name__ == "__main__":
    main()
