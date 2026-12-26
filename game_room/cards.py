"""Card games, Cake Shop and Memory Match. Each class has step(action) and view()."""
import random

def deck():
    d = [(r, s) for s in range(4) for r in range(1, 14)]
    random.shuffle(d)
    return d

def name(c):
    if c[0] == 0: return "🃏"
    return "A23456789TJQK"[c[0]-1].replace("T", "10") + "♠♥♦♣"[c[1]]

def card(c, action="", sel=False, hide=False):
    return {"t": "" if hide else name(c), "a": action, "sel": sel, "back": hide,
            "r": 0 if hide else c[0], "s": c[1],
            "red": not hide and c[1] in (1, 2)}

def tile(text, action="", sel=False):
    return {"t": text, "a": action, "sel": sel}

def screen(status, rows, buttons=(), over=False):
    return {"status": status, "over": over, "rows": [{"label": l, "cards": c} for l, c in rows],
            "buttons": [{"t": t, "a": a} for t, a in buttons]}

class Solitaire:
    def __init__(self):
        d = deck()
        self.cols = [[[d.pop(), j == i] for j in range(i+1)] for i in range(7)]
        self.stock, self.waste, self.home, self.sel = d, [], [[], [], [], []], None

    def picked(self):
        if self.sel == "w": return self.waste[-1:]
        if not self.sel: return []
        c, i = map(int, self.sel[1:].split(":"))
        return [x[0] for x in self.cols[c][i:]]

    def remove(self):
        if self.sel == "w": self.waste.pop()
        else:
            c, i = map(int, self.sel[1:].split(":"))
            del self.cols[c][i:]
            if self.cols[c]: self.cols[c][-1][1] = True

    def step(self, a):
        if not a: return
        cards = self.picked()
        if a == "s":
            if self.stock: self.waste.append(self.stock.pop())
            else: self.stock, self.waste = self.waste[::-1], []
        elif len(cards) == 1 and (a == self.sel or a[0] == "f"):
            r, s = cards[0]
            if len(self.home[s]) == r-1:
                self.remove(); self.home[s].append((r, s))
        elif cards and a[0] in "tc":
            col = self.cols[int(a[1:].split(":")[0])]
            r, s = cards[0]
            top = col[-1][0] if col else None
            if (r == 13 if not top else top[0] == r+1 and (top[1] in (1, 2)) != (s in (1, 2))):
                self.remove(); col += [[c, True] for c in cards]
            else:
                self.sel = a if a[0] == "t" else None
                return
        elif a == "w" or a[0] == "t":
            self.sel = a
            return
        self.sel = None

    def view(self):
        top = [tile("Draw" if self.stock else "↻", "s")]
        top += [card(self.waste[-1], "w", self.sel == "w")] if self.waste else []
        homes = [card(h[-1], f"f{i}") if h else tile("♠♥♦♣"[i], f"f{i}") for i, h in enumerate(self.home)]
        rows = [("Stock", top), ("Foundations", homes)]
        for c, col in enumerate(self.cols):
            rows.append((f"Column {c+1}", [card(x, f"t{c}:{i}" if up else "", self.sel == f"t{c}:{i}", not up)
                                           for i, (x, up) in enumerate(col)] or [tile("King", f"c{c}")]))
        won = all(len(h) == 13 for h in self.home)
        return dict(screen("You won!" if won else "Click a card, then where it goes. Click it twice to send it home.", rows, over=won), layout="klondike")

WHO = ["You", "Ali", "Sara", "Bilal"]

class Table:
    """Shared parts of the hand-held card games."""
    def deal(self, d, players):
        self.hands = [sorted(d[i::players], key=lambda c: (c[1], c[0])) for i in range(players)]
        self.log = []

    def others(self):
        return [(f"{WHO[i]}: {len(h)} cards", [card((1, 0), hide=True)] * min(len(h), 13))
                for i, h in enumerate(self.hands) if i]

class Thulla(Table):
    def __init__(self):
        self.deal(deck(), 4)
        self.trick, self.first, self.last, self.gone = [], True, [], []
        self.events, self.base = [], []
        self.turn = next(i for i, h in enumerate(self.hands) if (1, 0) in h)
        self.run()

    def alive(self): return [i for i, h in enumerate(self.hands) if h]
    def over(self): return not self.trick and len(self.alive()) < 2

    def legal(self, p):
        h = self.hands[p]
        if not self.trick: return [(1, 0)] if (1, 0) in h else h
        return [c for c in h if c[1] == self.trick[0][1][1]] or h

    def play(self, c):
        p = self.turn
        self.hands[p].remove(c)
        self.trick.append((p, c))
        self.events.append(dict(card(c), who=p))
        lead = self.trick[0][1][1]
        high = max((t for t in self.trick if t[1][1] == lead), key=lambda t: t[1][0] % 13 or 13)[0]
        cut = c[1] != lead and not self.first
        waiting = [(p+k) % 4 for k in range(1, 4) if self.hands[(p+k) % 4] and (p+k) % 4 not in [t[0] for t in self.trick]]
        if cut or not waiting:
            self.log.append(", ".join(f"{WHO[i]} {name(x)}" for i, x in self.trick))
            self.last = list(self.trick)
            if not cut: self.gone += [t[1] for t in self.trick]
            self.events[-1].update(end=True, taker=high if cut else None)
            if cut:
                self.hands[high] += [t[1] for t in self.trick]
                self.hands[high].sort(key=lambda x: (x[1], x[0]))
                self.log.append(f"Thulla! {WHO[high]} " + ("pick up." if high == 0 else "picks up."))
            self.trick, self.first = [], False
            self.turn = high
            while not self.hands[self.turn] and self.alive(): self.turn = (self.turn+1) % 4
        else:
            self.turn = waiting[0]

    def run(self):
        while not self.over() and self.turn != 0:
            choices = self.legal(self.turn)
            key = lambda c: c[0] % 13 or 13
            off = self.trick and choices[0][1] != self.trick[0][1][1]
            self.play(max(choices, key=key) if off else min(choices, key=key))

    def step(self, a):
        if a and not self.over():
            c = self.hands[0][int(a)] if int(a) < len(self.hands[0]) else None
            if c in self.legal(0):
                self.log, self.events, self.base = [], [], [dict(card(x), who=i) for i, x in self.trick]
                self.play(c); self.run()

    def view(self):
        status = "Your turn. Follow the suit if you can."
        if self.over():
            status = f"{WHO[self.alive()[0]]} is the Bhabhi!" if self.alive() else "Draw."
        rows = self.others() + [("Table", [card(c) for _, c in self.trick]),
                                ("Your hand", [card(c, str(i)) for i, c in enumerate(self.hands[0])])]
        thulla = next((x for x in reversed(self.log) if x.startswith("Thulla")), "")
        seats = lambda t: [dict(card(c), who=p) for p, c in t]
        out = [("".join(" " + name((r, s))[:-1] for r, s2 in sorted((c for c in self.gone), key=lambda c: c[0] % 13 or 13) if s2 == s) or " none") for s in range(4)]
        return dict(screen(f"{status} {thulla}", rows, over=self.over()), layout="thulla", names=WHO, events=self.events, base=self.base,
                    counts=[len(h) for h in self.hands], trick=seats(self.trick), last=seats(self.last),
                    out=[f"{'♠♥♦♣'[s]} {out[s]}" for s in range(4)])

class Bluff(Table):
    def __init__(self):
        self.deal(deck(), 4)
        self.pile, self.sel, self.turn, self.rank = [], set(), 0, 1
        self.last = self.winner = None

    def claim(self, p, cards):
        for c in cards: self.hands[p].remove(c)
        self.pile += cards
        self.last = (p, cards, self.rank)
        self.log = [f"{WHO[p]} claims {len(cards)} x {name((self.rank, 0))[:-1]}."]

    def challenge(self, by):
        p, cards, rank = self.last
        loser = by if all(c[0] == rank for c in cards) else p
        self.hands[loser] += self.pile
        self.hands[loser].sort(key=lambda x: (x[1], x[0]))
        self.log.append(f"{WHO[by]} called bluff. {WHO[loser]} takes the pile.")
        self.pile = []

    def settle(self):
        p = self.last[0]
        if not self.hands[p]: self.winner = p
        self.turn, self.rank, self.last = (p+1) % 4, self.rank % 13 + 1, None

    def step(self, a):
        if not a or self.winner is not None: return
        if a.isdigit() and not self.last:
            i = int(a)
            if i < len(self.hands[0]) and (i in self.sel or len(self.sel) < 4): self.sel ^= {i}
            return
        if a == "play" and self.sel and not self.last:
            self.claim(0, [self.hands[0][i] for i in self.sel])
            self.sel = set()
            if random.random() < .3: self.challenge(random.randint(1, 3))
            self.settle()
        elif a in ("call", "pass") and self.last:
            if a == "call": self.challenge(0)
            self.settle()
        else: return
        if self.winner is None and self.turn:
            h = self.hands[self.turn]
            real = [c for c in h if c[0] == self.rank]
            self.claim(self.turn, real or random.sample(h, 1))

    def view(self):
        rows = self.others() + [(f"Pile: {len(self.pile)} cards", [card((1, 0), hide=True)] if self.pile else []),
            ("Your hand (pick 1 to 4)", [card(c, str(i), i in self.sel) for i, c in enumerate(self.hands[0])])]
        over = self.winner is not None
        buttons = [] if over else [("Call bluff", "call"), ("Let it go", "pass")] if self.last else [(f"Play as {name((self.rank, 0))[:-1]}", "play")]
        status = f"{WHO[self.winner]} won!" if over else " ".join(self.log) or "Pick cards and play them."
        return screen(status, rows, buttons, over)

class Dakaiti:
    """Match a table rank to take it; match the top of the rival's pile to steal the whole pile."""
    def __init__(self):
        self.d = deck()
        self.table = [self.d.pop() for _ in range(4)]
        self.hands, self.piles, self.log = [[], []], [[], []], ""
        self.refill()

    def refill(self):
        if not any(self.hands):
            for h in self.hands:
                h += [self.d.pop() for _ in range(4) if self.d]

    def play(self, p, c):
        self.hands[p].remove(c)
        rival = self.piles[1-p]
        if rival and rival[-1][0] == c[0]:
            self.piles[p] += rival + [c]; rival.clear()
            self.log = f"{WHO[p]} robbed the pile!"
            return
        match = [t for t in self.table if t[0] == c[0]]
        if match:
            self.table = [t for t in self.table if t not in match]
            self.piles[p] += match + [c]
        else: self.table.append(c)

    def step(self, a):
        if not a or int(a) >= len(self.hands[0]): return
        self.log = ""
        self.play(0, self.hands[0][int(a)])
        if self.hands[1]:
            ranks = [t[0] for t in self.table] + [c[0] for c in self.piles[0][-1:]]
            self.play(1, next((c for c in self.hands[1] if c[0] in ranks), self.hands[1][0]))
        self.refill()

    def view(self):
        over = not any(self.hands)
        mine, theirs = map(len, self.piles)
        status = ("You won!" if mine > theirs else "Ali won." if theirs > mine else "Draw.") if over else self.log or "Your turn."
        rows = [(f"Ali's pile: {theirs}", [card(c) for c in self.piles[1][-1:]]),
                ("Table", [card(c) for c in self.table]),
                (f"Your pile: {mine}", [card(c) for c in self.piles[0][-1:]]),
                ("Your hand", [card(c, str(i)) for i, c in enumerate(self.hands[0])])]
        return screen(status, rows, over=over)

class Joker(Table):
    def __init__(self):
        d = deck() + [(0, 0)]
        random.shuffle(d)
        self.deal(d, 3)
        for p in range(3): self.pairs(p)

    def pairs(self, p):
        keep = []
        for c in self.hands[p]:
            twin = next((k for k in keep if k[0] == c[0]), None)
            if twin: keep.remove(twin)
            else: keep.append(c)
        random.shuffle(keep)
        self.hands[p] = keep

    def over(self): return sum(map(bool, self.hands)) < 2

    def draw(self, p):
        q = next(((p+k) % 3 for k in (1, 2) if self.hands[(p+k) % 3]), None)
        if q is None or not self.hands[p]: return
        self.hands[p].append(self.hands[q].pop(random.randrange(len(self.hands[q]))))
        self.pairs(p)

    def step(self, a):
        if a and not self.over():
            self.draw(0); self.draw(1); self.draw(2)
            while not self.hands[0] and not self.over(): self.draw(1); self.draw(2)

    def view(self):
        over = self.over()
        loser = next((i for i, h in enumerate(self.hands) if h), 0)
        status = f"{WHO[loser]} got stuck with the Joker!" if over else "Press the button to draw a hidden card from the next player."
        return screen(status, self.others() + [("Your hand", [card(c) for c in self.hands[0]])],
                      [] if over else [("Draw a card", "d")], over)

class Cake:
    ITEMS = ["🌾 Flour", "🥚 Eggs", "🥛 Milk", "🍬 Sugar", "🧈 Butter", "🍫 Cocoa", "🍓 Berries", "🕯️ Candle"]

    def __init__(self):
        self.score = 0
        self.order()

    def order(self):
        self.want, self.bowl = random.sample(self.ITEMS, 4), []

    def step(self, a):
        if not a: return
        if a == "next": self.order()
        elif len(self.bowl) < 4:
            self.bowl.append(self.ITEMS[int(a)])
            if self.bowl == self.want: self.score += 1

    def view(self):
        done = len(self.bowl) == 4
        status = ("🎂 Perfect cake!" if self.bowl == self.want else "That cake flopped.") if done else "Add the ingredients in the order shown."
        rows = [("Order", [tile(x) for x in self.want]), ("Your bowl", [tile(x) for x in self.bowl]),
                ("Shelf", [tile(x, str(i)) for i, x in enumerate(self.ITEMS)])]
        return dict(screen(f"{status} Cakes made: {self.score}", rows, [("Next order", "next")] if done else []),
                    layout="cake", done=done, good=self.bowl == self.want)

class Memory:
    def __init__(self):
        self.tiles = list("🍎🍌🍇🍉🍒🥝🍍🥥") * 2
        random.shuffle(self.tiles)
        self.found, self.open, self.moves = set(), [], 0

    def step(self, a):
        if not a: return
        i = int(a)
        if len(self.open) == 2: self.open = []
        if i in self.found or i in self.open: return
        self.open.append(i)
        if len(self.open) == 2:
            self.moves += 1
            if self.tiles[self.open[0]] == self.tiles[self.open[1]]: self.found |= set(self.open)

    def view(self):
        cells = [tile(t if i in self.found or i in self.open else "?", str(i), i in self.found) for i, t in enumerate(self.tiles)]
        over = len(self.found) == 16
        return screen(f"{'You won! ' if over else ''}Moves: {self.moves}", [("", cells[i:i+4]) for i in range(0, 16, 4)], over=over)

GAMES = {"solitaire": Solitaire, "thulla": Thulla, "bluff": Bluff, "dakaiti": Dakaiti,
         "joker": Joker, "cake": Cake, "memory": Memory}
