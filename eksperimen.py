"""Menjalankan seluruh eksperimen Bagian V; hasil di folder hasil/."""
import csv, os, statistics as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import fuzzy, ga
from environment import Peta
from search import ALGORITMA, cari
from sistem import siapkan

os.makedirs("hasil", exist_ok=True)
peta = Peta()
bobot = peta.cfg["bobot_prioritas"]

def tabel(nama, kepala, baris):
    with open(f"hasil/{nama}.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([kepala] + baris)
    print(f"\n== {nama} ==")
    for b in [kepala] + baris:
        print(" | ".join(str(x) for x in b))

# 1. Pencarian jalur (waktu = rata-rata 30 kali)
titik = {"P": peta.posko, **{k: v["posisi"] for k, v in peta.korban.items()}}
data = []
for a, b in [("P", "K2"), ("P", "K6"), ("P", "K9"), ("K5", "K4"), ("K8", "K10"), ("K3", "K7")]:
    for algo in ALGORITMA:
        ulang = [cari(peta, algo, titik[a], titik[b]) for _ in range(30)]
        h = ulang[0]
        data.append([f"{a}-{b}", algo, h["langkah"], h["biaya"], h["diperiksa"],
                     round(st.mean(u["ms"] for u in ulang), 4)])
tabel("1_pencarian", ["pasangan", "algoritma", "langkah", "biaya", "diperiksa", "ms"], data)

# 2. Fuzzy
kombinasi = [(0, 0), (200, 10), (0, 10), (200, 0), (100, 5), (50, 2), (150, 8)]
tabel("2_fuzzy", ["air_cm", "kerentanan", "prioritas"],
      [[a, r, round(fuzzy.prioritas(a, r), 2)] for a, r in kombinasi])
fig, axs = plt.subplots(3, 1, figsize=(7, 8))
for ax, (judul, himpunan, maks) in zip(axs, [("Tinggi air (cm)", fuzzy.AIR, 200),
        ("Kerentanan", fuzzy.RENTAN, 10), ("Prioritas", fuzzy.PRIORITAS, 100)]):
    x = [i * maks / 500 for i in range(501)]
    for nama, par in himpunan.items():
        ax.plot(x, [fuzzy.trapesium(v, *par) for v in x], label=nama)
    ax.set_title(judul); ax.legend()
fig.tight_layout(); fig.savefig("hasil/2_keanggotaan.png", dpi=150); plt.close(fig)

# 2b. Bukti fuzzy mengubah urutan
rute, biaya, prio, korban = siapkan(peta, "A*")
bukti = []
for label, air, rentan in [("K10 air 0, rentan 0", 0, 0), ("K10 air 200, rentan 10", 200, 10)]:
    p = dict(prio, K10=fuzzy.prioritas(air, rentan))
    u, f, _ = ga.jalankan(korban, biaya, p, bobot, **peta.cfg["ga"])
    bukti.append([label, round(p["K10"], 1), u.index("K10") + 1, " ".join(u), round(f, 1)])
tabel("2b_pengaruh_fuzzy", ["kondisi", "prioritas_K10", "giliran_K10", "urutan", "fitness"], bukti)

# 3. GA: 4 kombinasi parameter x 5 seed
konfigurasi = {"A: pop20 mut0.05": (20, 0.05), "B: pop20 mut0.3": (20, 0.3),
               "C: pop80 mut0.05": (80, 0.05), "D: pop80 mut0.3": (80, 0.3)}
data = []
plt.figure(figsize=(8, 5))
for nama, (pop, pm) in konfigurasi.items():
    runs = [ga.jalankan(korban, biaya, prio, bobot, populasi=pop, p_mutasi=pm, generasi=150, seed=s)
            for s in range(5)]
    nilai = [r[1] for r in runs]
    data.append([nama, round(min(nilai), 2), round(st.mean(nilai), 2), round(st.stdev(nilai), 2)])
    plt.plot([st.mean(g) for g in zip(*(r[2] for r in runs))], label=nama)
tabel("3_parameter_ga", ["konfigurasi", "terbaik", "rata_rata", "simpangan_baku"], data)
plt.xlabel("Generasi"); plt.ylabel("Fitness terbaik (rata-rata 5 seed)"); plt.legend()
plt.tight_layout(); plt.savefig("hasil/3_konvergensi.png", dpi=150); plt.close()

# 4. GA vs brute force (8 tujuan)
delapan = korban[:8]
_, fb = ga.brute_force(delapan, biaya, prio, bobot)
data = []
for s in range(5):
    _, f, _ = ga.jalankan(delapan, biaya, prio, bobot, **dict(peta.cfg["ga"], seed=s))
    data.append([s, round(f, 2), round(fb, 2), round((f - fb) / fb * 100, 3)])
tabel("4_ga_vs_bruteforce", ["seed", "fitness_ga", "fitness_bruteforce", "selisih_%"], data)
