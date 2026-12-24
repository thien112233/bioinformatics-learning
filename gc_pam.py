from Bio import SeqIO

record = SeqIO.read("gfp.fasta", "fasta")
seq = str(record.seq).upper()

# 1. GC content
gc = (seq.count("G") + seq.count("C")) / len(seq) * 100
print(f"Độ dài: {len(seq)} bp, GC content: {gc:.1f}%")

# 2. Tìm PAM NGG trên mạch xuôi, lấy 20 nt phía trước làm ứng viên gRNA
candidates = []
for i in range(20, len(seq) - 2):
    if seq[i + 1 : i + 3] == "GG":
        protospacer = seq[i - 20 : i]
        pam = seq[i : i + 3]
        candidates.append((i - 20 + 1, protospacer, pam))

print(f"Số ứng viên gRNA (mạch xuôi): {len(candidates)}")
for start, proto, pam in candidates[:5]:
    print(start, proto, pam)
