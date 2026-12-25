"""Fuzzy Mamdani (tanpa pustaka): tinggi air + kerentanan -> prioritas."""

def trapesium(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    if x > c:
        return (d - x) / (d - c)
    return 1.0

AIR = {"rendah": (0, 0, 40, 90), "sedang": (50, 100, 100, 150), "tinggi": (110, 160, 200, 200)}
RENTAN = {"rendah": (0, 0, 2, 5), "sedang": (2, 5, 5, 8), "tinggi": (5, 8, 10, 10)}
PRIORITAS = {"rendah": (0, 0, 20, 45), "sedang": (25, 50, 50, 75), "tinggi": (55, 80, 100, 100)}
ATURAN = {  # (air, kerentanan) -> prioritas
    ("rendah", "rendah"): "rendah", ("rendah", "sedang"): "rendah", ("rendah", "tinggi"): "sedang",
    ("sedang", "rendah"): "rendah", ("sedang", "sedang"): "sedang", ("sedang", "tinggi"): "tinggi",
    ("tinggi", "rendah"): "sedang", ("tinggi", "sedang"): "tinggi", ("tinggi", "tinggi"): "tinggi",
}

def prioritas(air, rentan):
    air, rentan = min(max(air, 0), 200), min(max(rentan, 0), 10)
    kuat = dict.fromkeys(PRIORITAS, 0.0)
    for (a, r), keluaran in ATURAN.items():          # AND = min, gabung = max
        w = min(trapesium(air, *AIR[a]), trapesium(rentan, *RENTAN[r]))
        kuat[keluaran] = max(kuat[keluaran], w)
    atas = bawah = 0.0
    for y in range(101):                              # defuzzifikasi centroid
        mu = max(min(kuat[k], trapesium(y, *PRIORITAS[k])) for k in PRIORITAS)
        atas += y * mu
        bawah += mu
    return atas / bawah if bawah else 0.0
