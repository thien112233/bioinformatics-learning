#!/usr/bin/env python3
"""Find SpCas9 gRNA candidates (NGG PAM) in a FASTA sequence.

Scans both strands for 5'-NGG-3' PAM sites, extracts the 20-nt protospacer
upstream of each PAM, filters by GC content and poly-T stretches, and writes
the result as a TSV.

Note: this is a first-pass candidate search. Off-target analysis and
efficiency scoring (e.g. with CRISPOR) are still required before use.
Limitations: expects a FASTA file with exactly one sequence (SeqIO.read)
and is intended for short target regions, not whole genomes.
"""

import argparse

from Bio import SeqIO

PROTOSPACER_LEN = 20
PAM_LEN = 3
POLY_T = "TTTT"


def gc_content(seq):
    """Return the GC content of a sequence as a percentage.

    Raises:
        ValueError: if `seq` is empty, since GC content is undefined then.
    """
    if not seq:
        raise ValueError("cannot compute GC content of an empty sequence")
    return (seq.count("G") + seq.count("C")) / len(seq) * 100


def has_poly_t(protospacer):
    """Return True if the protospacer contains a TTTT stretch.

    A run of four or more T bases acts as a termination signal for RNA
    polymerase III, so such guides are poorly expressed from a U6 promoter.
    """
    return POLY_T in protospacer


def find_candidates(seq, strand):
    """Find NGG PAM sites in `seq` and return gRNA candidates.

    Args:
        seq: Upper-case DNA string. For strand "-", this must be the
            reverse complement of the original forward sequence.
        strand: "+" or "-".

    Returns:
        List of (strand, start, protospacer, pam, gc_percent) tuples.
        `start` is 1-based and always refers to forward-strand coordinates:
        the leftmost base of the 23-nt region (protospacer + PAM).
    """
    n = len(seq)
    hits = []
    for i in range(PROTOSPACER_LEN, n - PAM_LEN + 1):
        # seq[i:i+3] is N-G-G when the two bases after N are "GG"
        if seq[i + 1 : i + 3] == "GG":
            protospacer = seq[i - PROTOSPACER_LEN : i]
            pam = seq[i : i + PAM_LEN]
            if strand == "+":
                start = i - PROTOSPACER_LEN + 1
            else:
                # Convert reverse-complement index back to forward coordinates
                start = n - i - 2
            hits.append((strand, start, protospacer, pam, gc_content(protospacer)))
    return hits


def parse_args():
    parser = argparse.ArgumentParser(
        description="Find SpCas9 gRNA candidates (NGG PAM) in a FASTA file."
    )
    parser.add_argument("fasta", nargs="?", default="gfp.fasta",
                        help="input FASTA file with a single sequence (default: gfp.fasta)")
    parser.add_argument("-o", "--output", default="grna_candidates.tsv",
                        help="output TSV file (default: grna_candidates.tsv)")
    parser.add_argument("--min-gc", type=float, default=40.0,
                        help="minimum protospacer GC%% (default: 40)")
    parser.add_argument("--max-gc", type=float, default=70.0,
                        help="maximum protospacer GC%% (default: 70)")
    parser.add_argument("--keep-poly-t", action="store_true",
                        help="keep protospacers containing a TTTT stretch "
                             "(discarded by default: TTTT terminates U6 transcription)")
    args = parser.parse_args()
    if args.min_gc > args.max_gc:
        parser.error(
            f"--min-gc ({args.min_gc:g}) must not be greater than "
            f"--max-gc ({args.max_gc:g})"
        )
    return args


def main():
    args = parse_args()

    record = SeqIO.read(args.fasta, "fasta")
    forward = str(record.seq).upper()
    if not forward:
        raise SystemExit(f"Error: {args.fasta} contains no sequence data.")
    reverse = str(record.seq.reverse_complement()).upper()

    print(f"Sequence: {record.id}")
    print(f"Length: {len(forward)} bp, GC content: {gc_content(forward):.1f}%")

    candidates = find_candidates(forward, "+") + find_candidates(reverse, "-")
    print(f"Total candidates (both strands): {len(candidates)}")

    filtered = [c for c in candidates if args.min_gc <= c[4] <= args.max_gc]
    print(f"After GC filter ({args.min_gc:g}-{args.max_gc:g}%): {len(filtered)}")

    if not args.keep_poly_t:
        filtered = [c for c in filtered if not has_poly_t(c[2])]
        print(f"After poly-T (TTTT) filter: {len(filtered)}")

    filtered.sort(key=lambda c: c[1])

    with open(args.output, "w") as out:
        out.write("strand\tstart\tprotospacer\tpam\tgc_percent\n")
        for strand, start, protospacer, pam, gc in filtered:
            out.write(f"{strand}\t{start}\t{protospacer}\t{pam}\t{gc:.1f}\n")

    print(f"Results written to {args.output}")


if __name__ == "__main__":
    main()
