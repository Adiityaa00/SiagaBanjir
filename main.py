"""SiagaBanjir - program utama.  python main.py [--config berkas] [--teks] [--algoritma A*]"""
import argparse
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.widgets import Button, RadioButtons, Slider
from environment import Peta
from search import ALGORITMA
from sistem import rencanakan

KODE = {".": 0, "~": 1, "!": 2, "#": 3}
WARNA = ListedColormap(["#eaf6ff", "#9fd3f5", "#3b8fd0", "#4a4a4a"])

class Aplikasi:
    def __init__(self, peta, algoritma):
        self.peta, self.algo, self.pilih, self.hasil, self.i = peta, algoritma, "K1", None, 0
        self.fig = plt.figure(figsize=(12, 7.5))
        self.ax = self.fig.add_axes([0.03, 0.05, 0.60, 0.88])
        self.info = self.fig.text(0.66, 0.95, "", va="top", family="monospace", fontsize=9)
        self.radio = RadioButtons(self.fig.add_axes([0.66, 0.27, 0.14, 0.17]), list(ALGORITMA),
                                  active=list(ALGORITMA).index(algoritma))
        self.radio.on_clicked(self.ganti_algo)
        k = peta.korban[self.pilih]
        self.s_air = Slider(self.fig.add_axes([0.73, 0.20, 0.21, 0.03]), "Air (cm)", 0, 200, valinit=k["air"], valstep=5)
        self.s_rentan = Slider(self.fig.add_axes([0.73, 0.15, 0.21, 0.03]), "Rentan", 0, 10, valinit=k["rentan"], valstep=1)
        self.s_air.on_changed(self.ubah_fuzzy)
        self.s_rentan.on_changed(self.ubah_fuzzy)
        self.tombol = Button(self.fig.add_axes([0.66, 0.05, 0.28, 0.06]), "Rencanakan & Jalankan")
        self.tombol.on_clicked(self.jalankan)
        self.fig.canvas.mpl_connect("button_press_event", self.klik)
        self.timer = self.fig.canvas.new_timer(interval=60)
        self.timer.add_callback(self.langkah)
        self.gambar()

    def gambar(self):
        p = self.peta
        self.ax.clear()
        self.ax.imshow([[KODE[s] for s in b] for b in p.grid], cmap=WARNA, vmin=0, vmax=3)
        self.ax.set_xticks(range(p.lebar)); self.ax.set_yticks(range(p.tinggi))
        self.ax.tick_params(labelsize=7)
        self.ax.set_title("Klik kiri: pasang/hapus rintangan | Klik korban: pilih | Klik kanan: pindahkan korban", fontsize=9)
        self.ax.plot(p.posko[1], p.posko[0], "gs", ms=16)
        for nama, k in p.korban.items():
            r, c = k["posisi"]
            self.ax.plot(c, r, "o", ms=19, color="orange" if nama == self.pilih else "red")
            self.ax.text(c, r, nama, ha="center", va="center", fontsize=7, color="white", weight="bold")
        teks = [f"Algoritma : {self.algo}", f"Dipilih   : {self.pilih}", ""]
        if self.hasil:
            h = self.hasil
            self.ax.plot([c for r, c in h["jalur"]], [r for r, c in h["jalur"]], color="#e67e22", lw=1.5, alpha=0.7)
            self.perahu, = self.ax.plot(p.posko[1], p.posko[0], "D", ms=11, color="yellow", mec="black")
            teks += [f"Total biaya : {h['biaya']}", f"Langkah     : {len(h['jalur']) - 1}",
                     f"Fitness     : {h['fitness']:.1f}", "", "Urutan (prioritas fuzzy):"]
            teks += [f" {n:2}. {k:4} {h['prio'][k]:5.1f}" for n, k in enumerate(h["urutan"], 1)]
            if h["terisolasi"]:
                teks.append("Terisolasi: " + ", ".join(h["terisolasi"]))
        self.info.set_text("\n".join(teks))
        self.fig.canvas.draw_idle()

    def reset(self):
        self.timer.stop(); self.hasil = None; self.gambar()

    def ganti_algo(self, nama):
        self.algo = nama; self.reset()

    def ubah_fuzzy(self, _):
        self.peta.korban[self.pilih].update(air=self.s_air.val, rentan=self.s_rentan.val)
        self.reset()

    def klik(self, e):
        if e.inaxes != self.ax or e.xdata is None:
            return
        p, pos = self.peta, (round(e.ydata), round(e.xdata))
        if not (0 <= pos[0] < p.tinggi and 0 <= pos[1] < p.lebar):
            return
        di_sini = next((n for n, k in p.korban.items() if k["posisi"] == pos), None)
        if di_sini:
            self.pilih = di_sini
            k = dict(p.korban[di_sini])
            for s, v in ((self.s_air, k["air"]), (self.s_rentan, k["rentan"])):
                s.eventson = False; s.set_val(v); s.eventson = True
        elif pos != p.posko and e.button == 3 and p.bisa_dilewati(pos):
            p.korban[self.pilih]["posisi"] = pos
        elif pos != p.posko and e.button == 1:
            asli = p.cfg["peta"][pos[0]][pos[1]]
            p.grid[pos[0]][pos[1]] = "#" if p.grid[pos[0]][pos[1]] != "#" else (asli if asli != "#" else ".")
        self.reset()

    def jalankan(self, _=None):
        self.timer.stop()
        self.hasil, self.i = rencanakan(self.peta, self.algo), 0
        self.gambar(); self.timer.start()

    def langkah(self):
        if not self.hasil or self.i >= len(self.hasil["jalur"]):
            self.timer.stop(); return
        r, c = self.hasil["jalur"][self.i]
        self.perahu.set_data([c], [r]); self.i += 1
        self.fig.canvas.draw_idle()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--algoritma", default="A*", choices=list(ALGORITMA))
    ap.add_argument("--teks", action="store_true", help="tanpa jendela grafis")
    arg = ap.parse_args()
    peta = Peta(arg.config)
    if arg.teks:
        h = rencanakan(peta, arg.algoritma)
        print("Urutan :", " -> ".join(["Posko"] + h["urutan"] + ["Posko"]))
        print(f"Biaya  : {h['biaya']} | Fitness: {h['fitness']:.1f} | Terisolasi: {h['terisolasi']}")
    else:
        app = Aplikasi(peta, arg.algoritma)
        plt.show()
