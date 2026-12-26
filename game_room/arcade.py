"""Pac-Man and Minesweeper. The game state lives here in Python."""
import random
import cards

MAZE = ["###############", "#o...........o#", "#.##.##.##.##.#", "#.............#",
        "#.##.#...#.##.#", "#....#GGG#....#", "#.##.#####.##.#", "#......P......#",
        "#.##.##.##.##.#", "#o...........o#", "###############"]
DIRS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}

class Ghost:
    def __init__(self, pos):
        self.home = self.pos = pos
        self.last = (0, 0)

class PacMan:
    def __init__(self):
        self.grid = [list(row) for row in MAZE]
        self.ghosts, self.lives, self.score = [], 3, 0
        self.power = self.tick = 0
        for r, row in enumerate(self.grid):
            for c, ch in enumerate(row):
                if ch == "P":
                    self.start = self.pos = (r, c)
                    self.grid[r][c] = " "
                if ch == "G":
                    self.ghosts.append(Ghost((r, c)))
                    self.grid[r][c] = " "
        self.dir = self.want = (0, 0)

    def move(self, pos, d):
        r, c = pos[0] + d[0], pos[1] + d[1]
        return pos if self.grid[r][c] == "#" else (r, c)

    def left(self):
        return sum(row.count(".") + row.count("o") for row in self.grid)

    def over(self):
        return self.lives == 0 or not self.left()

    def hit(self):
        for g in self.ghosts:
            if g.pos != self.pos:
                continue
            if self.power:
                g.pos, self.score = g.home, self.score + 200
            else:
                self.lives -= 1
                self.pos, self.dir, self.want = self.start, (0, 0), (0, 0)
                for other in self.ghosts:
                    other.pos = other.home
                return

    def step(self, key):
        self.want = DIRS.get(key, self.want)
        if self.over() or self.want == (0, 0):
            return
        self.tick += 1
        self.power = max(0, self.power - 1)
        if self.move(self.pos, self.want) != self.pos:
            self.dir = self.want
        self.pos = self.move(self.pos, self.dir)
        r, c = self.pos
        if self.grid[r][c] in ".o":
            if self.grid[r][c] == "o":
                self.power = 30
            self.score += 10
            self.grid[r][c] = " "
        self.hit()
        if self.tick % 3:           # ghosts are a bit slower than Pac-Man
            for g in self.ghosts:
                options = [d for d in DIRS.values() if self.move(g.pos, d) != g.pos]
                options = [d for d in options if d != (-g.last[0], -g.last[1])] or options
                def distance(d):
                    r, c = self.move(g.pos, d)
                    return abs(r - self.pos[0]) + abs(c - self.pos[1])
                if random.random() < .5:
                    g.last = (max if self.power else min)(options, key=distance)
                else:
                    g.last = random.choice(options)
                g.pos = self.move(g.pos, g.last)
            self.hit()

    def view(self):
        cells = [ch for row in self.grid for ch in row]
        for g in self.ghosts:
            cells[g.pos[0] * 15 + g.pos[1]] = "F" if self.power else "G"
        cells[self.pos[0] * 15 + self.pos[1]] = "P"
        end = "" if not self.over() else "You won! " if self.lives else "Game over. "
        return {"board": cells, "cols": 15, "over": self.over(),
                "status": f"{end}Score {self.score}, lives {self.lives}"}

class Mines:
    size, count = 9, 10

    def __init__(self):
        self.mines, self.open, self.flags, self.lost = set(), set(), set(), False

    def near(self, i):
        r, c = divmod(i, 9)
        return [y * 9 + x for y in range(max(0, r-1), min(9, r+2))
                for x in range(max(0, c-1), min(9, c+2)) if y * 9 + x != i]

    def won(self):
        return len(self.open) == 81 - self.count

    def step(self, action):
        if not action or self.lost or self.won():
            return
        kind, i = action[0], int(action[1:])
        if not 0 <= i < 81 or i in self.open:
            return
        if kind == "f":
            self.flags ^= {i}
            return
        if i in self.flags:
            return
        if not self.mines:          # the first click is always safe
            safe = {i, *self.near(i)}
            self.mines = set(random.sample([x for x in range(81) if x not in safe], self.count))
        if i in self.mines:
            self.lost = True
            return
        todo = [i]
        while todo:
            j = todo.pop()
            if j in self.open:
                continue
            self.open.add(j)
            self.flags.discard(j)
            if not self.mines.intersection(self.near(j)):
                todo += self.near(j)

    def view(self):
        cells = []
        for i in range(81):
            if i in self.open:
                cells.append(str(len(self.mines.intersection(self.near(i)))))
            elif self.lost and i in self.mines:
                cells.append("*")
            else:
                cells.append("F" if i in self.flags else "")
        status = "Boom! You hit a mine." if self.lost else "You won!" if self.won() else f"Mines left: {self.count - len(self.flags)}"
        return {"board": cells, "cols": 9, "over": self.lost or self.won(), "status": status}

GAMES = {"pacman": PacMan, "mines": Mines}
GAMES.update(cards.GAMES)
state = {}

def handle(data):
    kind = data["game"]
    if data.get("new") or kind not in state:
        state[kind] = GAMES[kind]()
    state[kind].step(data.get("action"))
    return state[kind].view()
