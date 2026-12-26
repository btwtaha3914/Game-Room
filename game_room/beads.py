"""12 Beads (Barah Goti) on a 5x5 board. A captures by jumping; a chain of jumps must be finished."""
import random

def new():
    return {"board": ["b"]*12 + [""] + ["a"]*12, "turn": 0, "chain": None}
    
def steps(i):
    r, c = divmod(i, 5)
    dirs = [(1,0),(-1,0),(0,1),(0,-1)]
    if (r+c) % 2 == 0: dirs += [(1,1),(1,-1),(-1,1),(-1,-1)]
    for dr, dc in dirs:
        if 0 <= r+dr < 5 and 0 <= c+dc < 5:
            x, y = r+2*dr, c+2*dc
            yield (r+dr)*5 + c+dc, (x*5+y if 0 <= x < 5 and 0 <= y < 5 else None)

def legal(s):
    b, me = s["board"], "ab"[s["turn"]]
    mine = [s["chain"]] if s["chain"] is not None else [i for i in range(25) if b[i] == me]
    moves = []
    for i in mine:
        for near, far in steps(i):
            if not b[near] and s["chain"] is None: moves.append((i, near))
            elif b[near] and b[near] != me and far is not None and not b[far]: moves.append((i, far))
    return moves

def jumped(a, z):
    return next((n for n, f in steps(a) if f == z), None)

def apply(s, move):
    a, z = move
    b, mid = s["board"][:], jumped(a, z)
    b[z], b[a] = b[a], ""
    if mid is not None:
        b[mid] = ""
        t = {"board": b, "turn": s["turn"], "chain": z}
        if legal(t): return t
    return {"board": b, "turn": 1-s["turn"], "chain": None}

def result(s):
    return (1-s["turn"], False) if not legal(s) else (None, False)

def computer(s):
    def score(m):
        t = apply(s, m)
        gain = 3 if jumped(*m) is not None else 0
        if t["turn"] != s["turn"]:
            gain -= 3 * any(jumped(*r) is not None for r in legal(t))
        return gain + random.random()
    return max(legal(s), key=score)
