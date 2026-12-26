"""Game rules and computer player. Cell number = layer*9 + row*3 + column."""
from itertools import product
import beads
import chess_rules

def _lines():
    found = []
    for d in product((-1, 0, 1), repeat=3):
        if d <= (0, 0, 0):          # skip zero and mirrored directions
            continue
        for start in product(range(3), repeat=3):
            cells = [[s + i * step for s, step in zip(start, d)] for i in range(3)]
            if all(0 <= v < 3 for c in cells for v in c):
                found.append(tuple(z * 9 + r * 3 + c for z, r, c in cells))
    return found

LINES = _lines()                    # all 49 winning lines

def winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    return None, []

def computer_move(board):
    free = [i for i in range(27) if not board[i]]
    for mark in ("O", "X"):         # win first, otherwise block
        for i in free:
            trial = board[:]
            trial[i] = mark
            if winner(trial)[0]:
                return i

    def score(i):
        total = 0
        for line in LINES:
            if i in line:
                marks = {board[j] for j in line} - {""}
                total += 1 if not marks else 3 if len(marks) == 1 else 0
        return total
    return max(free, key=score)

def replay(moves, ai=False):
    board, played = [""] * 27, []
    for move in moves:
        if type(move) is not int or not 0 <= move < 27 or board[move] or winner(board)[0]:
            raise ValueError("That move is not allowed")
        board[move] = "XO"[len(played) % 2]
        played.append(move)
    if ai and len(played) % 2 and len(played) < 27 and not winner(board)[0]:
        move = computer_move(board)
        board[move] = "O"
        played.append(move)
    who, line = winner(board)
    return {"board": board, "moves": played, "winner": who, "line": line,
            "draw": not who and len(played) == 27}


def play(kind, moves, ai=False):
    """One entry point for all three games."""
    if kind == "ttt":
        d = replay(moves, ai)
        d["turn"] = len(d["moves"]) % 2
        d["winner"] = None if not d["winner"] else "XO".index(d["winner"])
        d["legal"] = [] if d["winner"] is not None else [i for i in range(27) if not d["board"][i]]
        return d
    rules = {"chess": chess_rules, "beads": beads}[kind]
    state, played = rules.new(), []

    def step(move):
        nonlocal state
        if move not in rules.legal(state) or rules.result(state) != (None, False):
            raise ValueError("That move is not allowed")
        state = rules.apply(state, move)
        played.append(move)

    for move in moves:
        step(tuple(move))
    while ai and state["turn"] == 1 and rules.result(state) == (None, False):
        step(rules.computer(state))
    winner, draw = rules.result(state)
    over = winner is not None or draw
    check = []
    if kind == "chess" and chess_rules.in_check(state, state["turn"]):
        check = [state["board"].index("Kk"[state["turn"]])]
    return {"board": state["board"], "moves": played, "turn": state["turn"], "winner": winner,
            "draw": draw, "legal": [] if over else rules.legal(state), "line": check}
