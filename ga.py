"""Genetic Algorithm untuk urutan penyelamatan (kromosom = permutasi ID korban)."""
import itertools, random

def evaluasi(urutan, biaya, prio, bobot):
    """Fitness (makin kecil makin baik) = biaya total + bobot x jumlah(prioritas/100 x waktu tiba).
    Rute berangkat dari posko dan kembali ke posko."""
    di, waktu, penalti = "P", 0, 0.0
    for k in urutan:
        waktu += biaya[di, k]
        penalti += prio[k] / 100 * waktu
        di = k
    return waktu + biaya[di, "P"] + bobot * penalti

def order_crossover(a, b, rng):
    i, j = sorted(rng.sample(range(len(a) + 1), 2))
    potong = a[i:j]
    sisa = [x for x in b if x not in potong]
    return sisa[:i] + potong + sisa[i:]

def mutasi(k, rng):
    i, j = sorted(rng.sample(range(len(k)), 2))
    if rng.random() < 0.5:
        k[i], k[j] = k[j], k[i]           # tukar
    else:
        k[i:j + 1] = k[i:j + 1][::-1]     # balik segmen

def jalankan(korban, biaya, prio, bobot, populasi=80, generasi=150, p_crossover=0.9,
             p_mutasi=0.2, elit=2, turnamen=3, seed=42):
    rng = random.Random(seed)
    nilai = lambda k: evaluasi(k, biaya, prio, bobot)
    if len(korban) < 2:
        return list(korban), nilai(korban), [nilai(korban)]
    pop = [rng.sample(korban, len(korban)) for _ in range(populasi)]
    riwayat = []
    for _ in range(generasi):
        pop.sort(key=nilai)
        riwayat.append(nilai(pop[0]))
        baru = [k[:] for k in pop[:elit]]                      # elitism
        while len(baru) < populasi:
            a = min(rng.sample(pop, turnamen), key=nilai)      # seleksi turnamen
            b = min(rng.sample(pop, turnamen), key=nilai)
            anak = order_crossover(a, b, rng) if rng.random() < p_crossover else a[:]
            if rng.random() < p_mutasi:
                mutasi(anak, rng)
            baru.append(anak)
        pop = baru
    terbaik = min(pop, key=nilai)
    riwayat.append(nilai(terbaik))
    return terbaik, nilai(terbaik), riwayat

def brute_force(korban, biaya, prio, bobot):
    terbaik = min(itertools.permutations(korban), key=lambda k: evaluasi(k, biaya, prio, bobot))
    return list(terbaik), evaluasi(terbaik, biaya, prio, bobot)
