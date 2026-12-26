"""Unit tests for find_grna_candidates.py.

Run with:

    pytest test_find_grna_candidates.py -v

The most error-prone part of the script is the coordinate conversion for
reverse-strand hits, so most tests check that invariant.
"""

from Bio.Seq import Seq

from find_grna_candidates import (
    PAM_LEN,
    PROTOSPACER_LEN,
    find_candidates,
    gc_content,
    has_poly_t,
)

REGION_LEN = PROTOSPACER_LEN + PAM_LEN  # 23


def revcomp(seq):
    return str(Seq(seq).reverse_complement())


def all_candidates(forward):
    """Return candidates from both strands, as the script does."""
    return find_candidates(forward, "+") + find_candidates(revcomp(forward), "-")


# --- gc_content -----------------------------------------------------------


def test_gc_content_all_gc():
    assert gc_content("GCGC") == 100.0


def test_gc_content_no_gc():
    assert gc_content("ATAT") == 0.0


def test_gc_content_half():
    assert gc_content("ATGC") == 50.0


# --- has_poly_t -----------------------------------------------------------


def test_has_poly_t_detects_tttt():
    assert has_poly_t("ACGTTTTACGTACGTACGTA")


def test_has_poly_t_allows_three_t():
    assert not has_poly_t("ACGTTTACGTACGTACGTAC")


def test_has_poly_t_detects_longer_run():
    assert has_poly_t("ACGTTTTTACGTACGTACGT")


# --- forward-strand coordinates -------------------------------------------


def test_forward_start_is_one_based():
    """A protospacer+PAM at the very start of the sequence reports start 1."""
    forward = "A" * PROTOSPACER_LEN + "AGG"
    hits = find_candidates(forward, "+")
    assert len(hits) == 1
    strand, start, protospacer, pam, _ = hits[0]
    assert (strand, start, pam) == ("+", 1, "AGG")
    assert protospacer == "A" * PROTOSPACER_LEN


def test_forward_start_points_at_region():
    """forward[start-1 : start+22] equals protospacer + PAM."""
    forward = "CCCC" + "A" * PROTOSPACER_LEN + "CGG" + "TTTT"
    hits = find_candidates(forward, "+")
    assert hits
    for _, start, protospacer, pam, _ in hits:
        region = forward[start - 1 : start - 1 + REGION_LEN]
        assert region == protospacer + pam


# --- reverse-strand coordinate conversion ---------------------------------


def test_reverse_start_points_at_region():
    """For a '-' hit, revcomp(forward[start-1 : start+22]) == protospacer + PAM.

    This is the invariant documented in the README and checked manually with
    `seqkit subseq -r <start>:<start+22> | seqkit seq -r -p`.
    """
    # Reverse complement of ("A" * 20 + "CGG") placed inside a longer sequence.
    forward = "GATC" + revcomp("A" * PROTOSPACER_LEN + "CGG") + "GATC"
    hits = find_candidates(revcomp(forward), "-")
    assert hits
    for strand, start, protospacer, pam, _ in hits:
        assert strand == "-"
        region = forward[start - 1 : start - 1 + REGION_LEN]
        assert revcomp(region) == protospacer + pam


def test_reverse_start_of_leftmost_hit():
    """A '-' hit covering the first 23 bases of the forward strand gets start 1."""
    forward = revcomp("A" * PROTOSPACER_LEN + "CGG")
    hits = find_candidates(revcomp(forward), "-")
    assert len(hits) == 1
    strand, start, protospacer, pam, _ = hits[0]
    assert (strand, start, pam) == ("-", 1, "CGG")
    assert protospacer == "A" * PROTOSPACER_LEN


def test_both_strand_invariant_on_mixed_sequence():
    """Every hit of either strand must round-trip to its forward region."""
    forward = (
        "ATGGCTAGCTAGGCTACGATCGGATCGATCGGCTAGCTAGCTAGGATCGATCGATCGGCTA"
        "GCTAGCTAGCTAGCTAGGCTAGCTAGCTAGCCTAGCTAGCTAGGCTAGCATCGATCGATCG"
    )
    hits = all_candidates(forward)
    assert len(hits) > 5  # sanity: the sequence really contains NGG sites
    for strand, start, protospacer, pam, _ in hits:
        region = forward[start - 1 : start - 1 + REGION_LEN]
        assert len(region) == REGION_LEN
        expected = region if strand == "+" else revcomp(region)
        assert expected == protospacer + pam


def test_all_starts_within_sequence():
    forward = "ATGGCTAGCTAGGCTACGATCGGATCGATCGGCTAGCTAGCTAGGATCGATCGATCGGCTA"
    for _, start, _, _, _ in all_candidates(forward):
        assert 1 <= start
        assert start - 1 + REGION_LEN <= len(forward)


# --- PAM recognition ------------------------------------------------------


def test_pam_requires_gg_at_positions_two_and_three():
    """NAG is not an NGG PAM and must not be reported."""
    forward = "A" * PROTOSPACER_LEN + "AAG"
    assert find_candidates(forward, "+") == []


def test_any_base_allowed_at_pam_position_one():
    for base in "ACGT":
        forward = "A" * PROTOSPACER_LEN + base + "GG"
        hits = find_candidates(forward, "+")
        assert len(hits) == 1, base
        assert hits[0][3] == base + "GG"


def test_pam_too_close_to_start_is_skipped():
    """A PAM with fewer than 20 bases upstream yields no candidate."""
    forward = "ACGT" + "AGG" + "ACGT"
    assert find_candidates(forward, "+") == []


def test_reported_gc_is_of_protospacer_not_region():
    forward = "GC" * (PROTOSPACER_LEN // 2) + "AGG"
    hits = find_candidates(forward, "+")
    assert len(hits) == 1
    assert hits[0][4] == 100.0
