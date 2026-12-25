# SiagaBanjir: Agen Perahu Penyelamat Korban Banjir

Perahu karet berangkat dari posko, menjemput 10 titik korban di kampung yang terendam, lalu kembali. Kondisi tiap korban tidak pasti (tinggi air dan kerentanan penghuni), dan pengguna bisa mengubahnya saat program berjalan.

Muatan perahu dianggap cukup untuk semua korban.

## Cara menjalankan
Butuh Python 3.9 atau lebih baru.

    pip install -r requirements.txt
    python main.py            # antarmuka grafis
    python main.py --teks     # hasil di terminal saja
    python eksperimen.py      # semua tabel dan grafik ke folder hasil/

## Pemakaian antarmuka
- Pilih algoritma (BFS, DFS, Greedy, A*), lalu tekan **Rencanakan & Jalankan**.
- Klik korban untuk memilihnya, lalu geser **Air** dan **Rentan** (masukan fuzzy).
- Klik kiri pada sel untuk memasang atau menghapus rintangan.
- Klik kanan pada sel kosong untuk memindahkan korban terpilih.

## Alur sistem
1. **Fuzzy** mengubah tinggi air dan kerentanan menjadi prioritas 0-100.
2. **Algoritma pencarian** terpilih menghitung jalur antarsemua titik.
3. **GA** menyusun urutan penjemputan dari biaya jalur dan prioritas.
4. Perahu dianimasikan mengikuti rute.

## Rancangan
**Peta** grid 18x18, bergerak 4 arah. Biaya masuk sel: air tenang 1, genangan berpuing 3, arus deras 5, bangunan tidak bisa dilewati.

**Heuristik A\*:** jarak Manhattan x biaya terkecil. Setiap rute butuh minimal sebanyak jarak Manhattan langkah dan tiap langkah berbiaya minimal sebesar biaya terkecil, sehingga tidak pernah melebih-lebihkan (admissible). Fuzzy tidak mengubah biaya jalur, jadi sifat ini tetap berlaku. Greedy memakai heuristik yang sama.

**Fuzzy (Mamdani, AND = min, agregasi = max, centroid).** Aturan:

| Air \ Rentan | rendah | sedang | tinggi |
|---|---|---|---|
| rendah | rendah | rendah | sedang |
| sedang | rendah | sedang | tinggi |
| tinggi | sedang | tinggi | tinggi |

**GA:** kromosom berupa permutasi korban; seleksi turnamen, order crossover, mutasi tukar atau balik segmen, dan elitism.

    fitness = biaya total + 0.3 x jumlah(prioritas/100 x biaya kumulatif saat tiba)

Makin kecil makin baik. Suku kedua membuat korban berprioritas tinggi cenderung dijemput lebih awal.

## Berkas
| Berkas | Isi |
|---|---|
| config.json | peta, korban, biaya, parameter GA |
| environment.py | model peta |
| search.py | BFS, DFS, Greedy, A* |
| fuzzy.py | sistem fuzzy |
| ga.py | GA dan brute force |
| sistem.py | integrasi modul |
| main.py | program utama dan visualisasi |
| eksperimen.py | pengujian |

## Batasan
- Kondisi air tidak berubah sendiri selama perahu berjalan.
- GA tidak menjamin solusi optimal.
- Jalur antartitik mengikuti algoritma terpilih, sehingga dengan DFS rutenya jauh lebih boros.

## Daftar pustaka
- Russell, S. & Norvig, P. *Artificial Intelligence: A Modern Approach*.
- Mamdani, E. H. & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller.
- Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*.
- Dokumentasi Matplotlib: https://matplotlib.org

## Penggunaan bantuan AI
Ide, kode program, dan README ini disusun dengan bantuan Claude (Anthropic).

## Demo pengaruh fuzzy
Jalankan dengan A*, klik **K10**, lalu catat urutannya. Geser **Air** dan **Rentan** K10 ke 0 dan jalankan lagi: giliran K10 mundur. Hasil pembandingnya ada di `hasil/2b_pengaruh_fuzzy.csv`.
