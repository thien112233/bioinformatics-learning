from Bio import SeqIO


def gc_content(s):
    """Tính GC% của một chuỗi."""
    return (s.count("G") + s.count("C")) / len(s) * 100


def find_candidates(seq, strand):
    """Tìm PAM NGG trên chuỗi seq, trả về danh sách ứng viên gRNA.

    Vị trí trả về là 1-based, tính theo mạch xuôi gốc, là đầu trái
    của cả vùng 23 nt (protospacer + PAM).
    """
    n = len(seq)
    results = []
    for i in range(20, n - 2):
        if seq[i + 1 : i + 3] == "GG":
            proto = seq[i - 20 : i]
            pam = seq[i : i + 3]
            if strand == "+":
                start = i - 20 + 1
            else:
                # Chuỗi seq lúc này là mạch ngược bổ sung, cần đổi về tọa độ mạch xuôi
                start = n - i - 2
            results.append((strand, start, proto, pam, gc_content(proto)))
    return results


record = SeqIO.read("gfp.fasta", "fasta")
fwd = str(record.seq).upper()
rev = str(record.seq.reverse_complement()).upper()

print(f"Độ dài: {len(fwd)} bp, GC content: {gc_content(fwd):.1f}%")

candidates = find_candidates(fwd, "+") + find_candidates(rev, "-")
print(f"Tổng ứng viên (cả hai mạch): {len(candidates)}")

# Lọc GC 40-70%
filtered = [c for c in candidates if 40 <= c[4] <= 70]
filtered.sort(key=lambda c: c[1])
print(f"Sau khi lọc GC 40-70%: {len(filtered)}")

# Ghi ra file TSV
with open("grna_candidates.tsv", "w") as f:
    f.write("strand\tstart\tprotospacer\tpam\tgc_percent\n")
    for strand, start, proto, pam, gc in filtered:
        f.write(f"{strand}\t{start}\t{proto}\t{pam}\t{gc:.1f}\n")

print("Đã ghi grna_candidates.tsv")
