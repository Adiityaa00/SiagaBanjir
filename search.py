"""BFS, DFS, Greedy Best-First, dan A* yang ditulis sendiri."""
import heapq, time
from collections import deque

def heuristik(peta, a, b):
    # Manhattan x biaya terkecil: tidak pernah melebihi biaya asli (admissible),
    # sebab di grid 4 arah perlu minimal sejumlah itu langkah, tiap langkah >= biaya minimum.
    return (abs(a[0] - b[0]) + abs(a[1] - b[1])) * min(peta.biaya.values())

def _jalur(induk, tujuan):
    jalur = []
    while tujuan is not None:
        jalur.append(tujuan)
        tujuan = induk[tujuan]
    return jalur[::-1]

def _bfs(peta, s, g):
    antre, induk, n = deque([s]), {s: None}, 0
    while antre:
        p = antre.popleft(); n += 1
        if p == g:
            return _jalur(induk, g), n
        for q in peta.tetangga(p):
            if q not in induk:
                induk[q] = p
                antre.append(q)
    return None, n

def _dfs(peta, s, g):
    tumpuk, induk, dikunjungi, n = [(s, None)], {}, set(), 0
    while tumpuk:
        p, asal = tumpuk.pop()
        if p in dikunjungi:
            continue
        dikunjungi.add(p); induk[p] = asal; n += 1
        if p == g:
            return _jalur(induk, g), n
        for q in reversed(list(peta.tetangga(p))):
            if q not in dikunjungi:
                tumpuk.append((q, p))
    return None, n

def _greedy(peta, s, g):
    antre, induk, n = [(heuristik(peta, s, g), s)], {s: None}, 0
    while antre:
        _, p = heapq.heappop(antre); n += 1
        if p == g:
            return _jalur(induk, g), n
        for q in peta.tetangga(p):
            if q not in induk:
                induk[q] = p
                heapq.heappush(antre, (heuristik(peta, q, g), q))
    return None, n

def _astar(peta, s, g):
    antre, induk, biaya, n = [(heuristik(peta, s, g), 0, s)], {s: None}, {s: 0}, 0
    while antre:
        _, gp, p = heapq.heappop(antre)
        if gp > biaya[p]:
            continue
        n += 1
        if p == g:
            return _jalur(induk, g), n
        for q in peta.tetangga(p):
            baru = gp + peta.ongkos(q)
            if baru < biaya.get(q, float("inf")):
                biaya[q], induk[q] = baru, p
                heapq.heappush(antre, (baru + heuristik(peta, q, g), baru, q))
    return None, n

ALGORITMA = {"BFS": _bfs, "DFS": _dfs, "Greedy": _greedy, "A*": _astar}

def cari(peta, nama, s, g):
    t = time.perf_counter()
    jalur, diperiksa = ALGORITMA[nama](peta, s, g)
    ms = (time.perf_counter() - t) * 1000
    return {"jalur": jalur, "langkah": len(jalur) - 1 if jalur else None,
            "biaya": sum(peta.ongkos(p) for p in jalur[1:]) if jalur else float("inf"),
            "diperiksa": diperiksa, "ms": ms}
