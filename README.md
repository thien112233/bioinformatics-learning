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
5. Discards protospacers containing a poly-T stretch (TTTT), which
   terminates transcription from a U6 promoter.
6. Writes the results to a TSV file.

### Usage

```bash
conda create -n bioinfo python=3.12 biopython
conda activate bioinfo

python find_grna_candidates.py gfp.fasta -o grna_candidates.tsv --min-gc 40 --max-gc 70
```

Add `--keep-poly-t` to keep protospacers containing TTTT (relevant only if the
guide is not expressed from a U6 promoter, e.g. for in-vitro transcribed gRNA
or RNP delivery).

### Example

Input: `gfp.fasta` (GenBank LN515608.1, partial *gfp* gene, 735 bp, GC 37.3%).

| Step | Candidates |
|---|---|
| NGG PAM sites, both strands | 51 |
| After GC filter (40-70%) | 24 |
| After poly-T (TTTT) filter | 23 |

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
- support other Cas variants or PAMs.

Use a dedicated tool such as [CRISPOR](http://crispor.tefor.net) to evaluate
shortlisted guides before ordering.

### Tests

Unit tests cover GC calculation, poly-T detection, PAM recognition and -
above all - the conversion of reverse-strand hits back to forward-strand
coordinates.

```bash
pip install pytest
pytest test_find_grna_candidates.py -v
```

### Roadmap

- [x] Reverse-strand and poly-T filters
- [x] Unit tests for coordinate conversion
- [x] FASTQ quality control (Phred scores)
- [ ] Amplicon analysis with CRISPResso2

## Requirements

- Python 3.12
- Biopython
- pytest (tests only)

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

## Project 2: FASTQ quality control

Per-read quality statistics for paired-end Illumina RNA-seq data from
chicken primordial germ cells (PGCs).

### Data

| Field | Value |
|---|---|
| Run | SRR26965672 (experiment SRX22659314, sample GSM7919621) |
| Sample | Chicken PGC, replicate 3 (*Gallus gallus*) |
| Comparison run | SRR26965671 (SRX22659315, GSM7919622): chicken embryonic stem cells (ESC), replicate 2 |
| Project | PRJNA1046234 (H3K9me3 in chicken PGCs, RNA-seq) |
| Platform | Illumina HiSeq 2500, paired-end 2 x 100 bp |
| Subset used | First 20,000 read pairs of each run (`fastq-dump -X 20000`) |

Download with `./download_data.sh` (PGC by default, or pass another accession).
The `data/` folder is git-ignored.

### Usage

```bash
python fastq_quality.py data/SRR26965672_1.fastq --min-q 30
```

### Results (20,000-pair subsets)

| | PGC R1 | PGC R2 | ESC R1 | ESC R2 |
|---|---|---|---|---|
| Mean read quality | 36.0 | 35.1 | 35.9 | 35.3 |
| Reads with mean Q >= 30 | 97.2% | 94.0% | 97.1% | 94.7% |

Both samples show the same pattern in FastQC: lower quality at the first
five bases, high quality (Q35-37) from base 6, and a slight decline towards
the read end. Read 2 is slightly worse than read 1, as is typical for
Illumina paired-end data. Quality differences between PGC and ESC are
negligible. Only the first reads of each run were analysed, so these
numbers are not representative of the full runs.
