"""Model lingkungan: peta grid berbobot yang dibaca dari config.json."""
import json

class Peta:
    def __init__(self, berkas="config.json"):
        with open(berkas, encoding="utf-8") as f:
            self.cfg = json.load(f)
        self.grid = [list(baris) for baris in self.cfg["peta"]]
        self.tinggi, self.lebar = len(self.grid), len(self.grid[0])
        if any(len(b) != self.lebar for b in self.grid):
            raise ValueError("Panjang semua baris peta harus sama")
        self.biaya = self.cfg["biaya"]
        self.posko = tuple(self.cfg["posko"])
        self.korban = {k: dict(v, posisi=tuple(v["posisi"])) for k, v in self.cfg["korban"].items()}
        for nama, pos in [("posko", self.posko)] + [(k, v["posisi"]) for k, v in self.korban.items()]:
            if not self.bisa_dilewati(pos):
                raise ValueError(f"{nama} berada di rintangan atau di luar peta: {pos}")

    def bisa_dilewati(self, p):
        r, c = p
        return 0 <= r < self.tinggi and 0 <= c < self.lebar and self.grid[r][c] != "#"

    def tetangga(self, p):
        r, c = p
        for q in ((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)):
            if self.bisa_dilewati(q):
                yield q

    def ongkos(self, p):
        """Biaya untuk MASUK ke sel p."""
        return self.biaya[self.grid[p[0]][p[1]]]
