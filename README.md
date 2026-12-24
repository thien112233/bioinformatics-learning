# Bioinformatics Learning

Practice projects while learning bioinformatics, with a focus on genome
editing in chicken primordial germ cells (PGCs) for reporter transgenic birds.

## Project 1: gRNA candidate finder

A small Python tool that finds SpCas9 guide RNA (gRNA) candidates in a
target sequence. It is the first step of a CRISPR design workflow.

### What it does

1. Reads a single-sequence FASTA file with Biopython.
2. Scans **both strands** for the 5'-NGG-3' PAM used by SpCas9.
3. Extracts the 20-nt protospacer immediately upstream of each PAM.
4. Filters candidates by protospacer GC content (default 40-70%).
5. Writes the results to a TSV file.

### Usage

```bash
conda create -n bioinfo python=3.12 biopython
conda activate bioinfo

python find_grna_candidates.py gfp.fasta -o grna_candidates.tsv --min-gc 40 --max-gc 70
```

### Example

Input: `gfp.fasta` (GenBank LN515608.1, partial *gfp* gene, 735 bp, GC 37.3%).

| Step | Candidates |
|---|---|
| NGG PAM sites, both strands | 51 |
| After GC filter (40-70%) | 24 |

### Output format

| Column | Description |
|---|---|
| `strand` | `+` forward, `-` reverse |
| `start` | 1-based start of the 23-nt region (protospacer + PAM), always in forward-strand coordinates |
| `protospacer` | 20-nt guide sequence (5'->3' on the targeted strand) |
| `pam` | NGG PAM |
| `gc_percent` | GC content of the protospacer |

### Validating coordinates

For a `-` strand hit, the reverse complement of the forward region must equal
protospacer + PAM. Example for the hit at position 157:

```bash
seqkit subseq -r 157:179 gfp.fasta | seqkit seq -r -p
```

### Limitations

This is a first-pass search only. It does **not** yet:

- check off-target sites in the genome,
- score gRNA on-target efficiency,
- flag poly-T stretches (TTTT) that terminate U6 transcription,
- support other Cas variants or PAMs.

Use a dedicated tool such as [CRISPOR](http://crispor.tefor.net) to evaluate
shortlisted guides before ordering.

### Roadmap

- [ ] Reverse-strand and poly-T filters
- [ ] Unit tests for coordinate conversion
- [ ] FASTQ quality control (Phred scores)
- [ ] Amplicon analysis with CRISPResso2

## Requirements

- Python 3.12
- Biopython

## Usage notes

- **Single-sequence input only.** The script uses `SeqIO.read`, which raises
  an error if the FASTA file contains more than one record. To support
  multi-FASTA input, switch to `SeqIO.parse` and add a sequence-ID column
  to the output TSV.
- **Intended for short target regions** (a gene, or a few kb around a
  knock-in site). It is not suitable for whole genomes: the number of
  candidates becomes unmanageable and genome-wide off-target search
  requires dedicated tools such as CRISPOR or Cas-OFFinder.
- **Ambiguous bases (N) are not handled.** Candidates overlapping `N`
  bases may be meaningless and should be inspected manually.
- **Reference differences.** The target sequence should match the cell
  line actually used (e.g. White Leghorn PGCs vs. the broiler reference
  genome). Sequence the target locus before ordering guides.
