"""Chess rules and computer player. Square 0 is a8, 63 is h1; capitals are White."""
import random
VAL = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 0}
ORTH = [(1,0),(-1,0),(0,1),(0,-1)]
DIAG = [(1,1),(1,-1),(-1,1),(-1,-1)]
JUMP = [(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]

def new():
    back = list("rnbqkbnr")
    board = back + ["p"]*8 + [""]*32 + ["P"]*8 + [c.upper() for c in back]
    return {"board": board, "turn": 0, "castle": {0, 7, 56, 63}, "ep": None, "quiet": 0}

def side(piece):
    return None if not piece else 0 if piece.isupper() else 1

def ray(i, dirs, slide):
    for dr, dc in dirs:
        r, c = i // 8 + dr, i % 8 + dc
        path = []
        while 0 <= r < 8 and 0 <= c < 8:
            path.append(r*8 + c)
            if not slide: break
            r, c = r + dr, c + dc
        yield path

def attacked(board, sq, by):
    for dirs, slide, kinds in ((ORTH,True,"rq"), (DIAG,True,"bq"), (JUMP,False,"n"), (ORTH+DIAG,False,"k")):
        for path in ray(sq, dirs, slide):
            for j in path:
                if board[j]:
                    if side(board[j]) == by and board[j].lower() in kinds: return True
                    break
    dr = 1 if by == 0 else -1
    return any(board[p[0]] == ("P" if by == 0 else "p") for p in ray(sq, [(dr,1),(dr,-1)], False) if p)

def pseudo(s):
    b, me = s["board"], s["turn"]
    for i, p in enumerate(b):
        if side(p) != me: continue
        kind = p.lower()
        if kind == "p":
            step = -8 if me == 0 else 8
            if not b[i+step]:
                yield i, i+step
                if i//8 == (6 if me == 0 else 1) and not b[i+2*step]: yield i, i+2*step
            for path in ray(i, [(step//8,1),(step//8,-1)], False):
                for j in path:
                    if side(b[j]) == 1-me or j == s["ep"]: yield i, j
            continue
        dirs = {"r": ORTH, "b": DIAG, "n": JUMP}.get(kind, ORTH+DIAG)
        for path in ray(i, dirs, kind in "rbq"):
            for j in path:
                if side(b[j]) != me: yield i, j
                if b[j]: break
        if kind == "k" and i == (60 if me == 0 else 4) and not attacked(b, i, 1-me):
            for rook, between, cross, to in ((i+3, (i+1,i+2), i+1, i+2), (i-4, (i-1,i-2,i-3), i-1, i-2)):
                if rook in s["castle"] and b[rook].lower() == "r" and side(b[rook]) == me \
                        and not any(b[x] for x in between) and not attacked(b, cross, 1-me):
                    yield i, to

def apply(s, move):
    a, z = move
    b = s["board"][:]
    p, taken = b[a], b[z]
    b[z], b[a] = p, ""
    ep = None
    if p.lower() == "p":
        if z == s["ep"]: b[z + (8 if s["turn"] == 0 else -8)] = ""
        if abs(z-a) == 16: ep = (a+z)//2
        if z < 8 or z > 55: b[z] = "Q" if p == "P" else "q"
    if p.lower() == "k" and abs(z-a) == 2:
        rook, to = (a+3, a+1) if z > a else (a-4, a-1)
        b[to], b[rook] = b[rook], ""
    return {"board": b, "turn": 1-s["turn"], "castle": s["castle"] - {a, z}, "ep": ep,
            "quiet": 0 if taken or p.lower() == "p" else s["quiet"]+1}

def in_check(s, who):
    return attacked(s["board"], s["board"].index("Kk"[who]), 1-who)

def legal(s):
    return [m for m in pseudo(s) if not in_check(apply(s, m), s["turn"])]

def result(s):
    """Returns (winner, draw)."""
    if not legal(s):
        return (1-s["turn"], False) if in_check(s, s["turn"]) else (None, True)
    return None, s["quiet"] >= 100 or all(p.lower() in ("", "k") for p in s["board"])

def computer(s):
    def value(piece): return VAL[piece.lower()] if piece else 0
    def score(m):
        t = apply(s, m)
        replies = legal(t)
        if not replies: return 1000 if in_check(t, t["turn"]) else -50
        risk = max(value(t["board"][z]) + (0 if attacked(t["board"], z, s["turn"]) else .5) if t["board"][z] else 0 for _, z in replies)
        if any(z == m[1] for _, z in replies): risk = max(risk, value(t["board"][m[1]]))
        centre = 3.5 - max(abs(m[1]//8 - 3.5), abs(m[1]%8 - 3.5))
        return value(s["board"][m[1]]) - risk + .1*centre + .5*in_check(t, t["turn"]) + random.random()*.1
    return max(legal(s), key=score)
