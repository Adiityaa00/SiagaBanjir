"""Integrasi: Fuzzy -> pencarian jalur -> GA."""
import ga
from fuzzy import prioritas
from search import cari

def siapkan(peta, algoritma):
    titik = {"P": peta.posko, **{k: v["posisi"] for k, v in peta.korban.items()}}
    rute = {(a, b): cari(peta, algoritma, titik[a], titik[b])
            for a in titik for b in titik if a != b}
    prio = {k: prioritas(v["air"], v["rentan"]) for k, v in peta.korban.items()}
    biaya = {ab: r["biaya"] for ab, r in rute.items()}
    terjangkau = [k for k in peta.korban
                  if biaya["P", k] < float("inf") and biaya[k, "P"] < float("inf")]
    return rute, biaya, prio, terjangkau

def rencanakan(peta, algoritma):
    rute, biaya, prio, korban = siapkan(peta, algoritma)
    urutan, fitness, riwayat = ga.jalankan(korban, biaya, prio, peta.cfg["bobot_prioritas"], **peta.cfg["ga"])
    urut = ["P"] + urutan + ["P"]
    jalur, total = [peta.posko], 0
    for a, b in zip(urut, urut[1:]):
        if a != b:
            jalur += rute[a, b]["jalur"][1:]
            total += biaya[a, b]
    return {"urutan": urutan, "jalur": jalur, "biaya": total, "fitness": fitness, "prio": prio,
            "riwayat": riwayat, "terisolasi": [k for k in peta.korban if k not in korban]}
