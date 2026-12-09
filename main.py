# 64-Maze Blitz solver: bitset BFS with a corridor fallback.
#
# Each maze is kept as raw bytes with its LF row terminators.  Translating
# open cells to the character '1' and walls/LFs to '0' and parsing that as a
# binary integer (both C-speed operations) gives one bit per cell, with the
# LF acting as a guard column so horizontal shifts never wrap between rows.
# A BFS layer is then a handful of big-int shifts/ORs/ANDs in C.
#
# Bitset layers cost the same however narrow the frontier is, so corridor
# mazes (serpentine/perfect, answers in the thousands) are far cheaper with
# a plain per-cell BFS.  Those are recognised early: low open density and
# almost no visited-cell growth in the first 32 layers (dense random mazes
# grow several times faster and stay on the bitset path).  A second check
# at layer 128 catches a corridor entered after an open start.  Switching
# restarts with the plain solver, which is cheaper than converting the
# visited bitset back to per-cell state.
#
# Revision note: the two paths must agree exactly -- both return the number
# of steps from S to E, or -1 when E is unreachable.  The corridor checks
# only choose *how* that distance is computed, never the answer itself, so
# any small optimisation below is kept semantics-preserving by construction.
import os
import sys

# '.'/'S'/'E' -> '1', everything else (walls, LF) -> '0'
_BITS = bytes(49 if c in b".SE" else 48 for c in range(256))
# '#'/'\n' -> 1 (blocked), everything else -> 0
_BLOCKED = bytes(1 if c in b"#\n" else 0 for c in range(256))


def plain(grid, width):
    """Flat BFS over the raw grid; dist 0=unvisited, 1=wall, else steps+2."""
    dist = [1] * width + list(grid.translate(_BLOCKED)) + [1] * width
    start = grid.find(83) + width  # 'S'
    goal = grid.find(69) + width  # 'E'
    dist[start] = 2
    queue = [start]
    append = queue.append
    for x in queue:  # appending during iteration extends the BFS queue
        d = dist[x] + 1
        answer = d - 2  # steps to any neighbour reached from x
        y = x - 1
        if dist[y] == 0:
            if y == goal:
                return answer
            dist[y] = d
            append(y)
        y = x + 1
        if dist[y] == 0:
            if y == goal:
                return answer
            dist[y] = d
            append(y)
        y = x - width
        if dist[y] == 0:
            if y == goal:
                return answer
            dist[y] = d
            append(y)
        y = x + width
        if dist[y] == 0:
            if y == goal:
                return answer
            dist[y] = d
            append(y)
    return -1


def solve(grid, rows, cols):
    size = len(grid)
    width = cols + 1  # LF guard column included
    avail = int(grid.translate(_BITS), 2)
    open_cells = avail.bit_count()
    low_density = open_cells * 20 < rows * cols * 13  # open ratio < 0.65
    # int(..., 2) puts the first cell at the most significant bit.
    top = size - 1
    frontier = 1 << (top - grid.find(83))  # 'S'
    target = 1 << (top - grid.find(69))  # 'E'
    avail ^= frontier
    depth = 0
    visited_32 = 0
    while True:
        frontier = (
            (frontier << 1) | (frontier >> 1)
            | (frontier << width) | (frontier >> width)
        ) & avail
        if not frontier:
            return -1
        depth += 1
        if frontier & target:
            return depth
        avail ^= frontier
        if low_density and (depth == 32 or depth == 128):
            visited = open_cells - avail.bit_count()
            if depth == 32:
                visited_32 = visited
                if visited <= 64:  # corridor: ~1-2 new cells per layer
                    return plain(grid, width)
            elif visited - visited_32 <= 192:
                return plain(grid, width)


def main():
    # Grading: the only file in /input is <id>.in; answer to /output/<id>.out.
    # Fall back to stdin/stdout only when /input has no .in file (sample).
    name = None
    try:
        for entry in os.listdir("/input"):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        pass
    if name is not None:
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()

    answers = []
    append = answers.append
    nl = data.find(b"\n")
    total = int(data[:nl])
    pos = nl + 1
    for _ in range(total):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        start = nl + 1
        pos = start + rows * (cols + 1)
        append(str(solve(data[start:pos], rows, cols)))
    out = ("\n".join(answers) + "\n").encode()

    if name is not None:
        try:
            with open("/output/" + name[:-3] + ".out", "wb") as fh:
                fh.write(out)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open("/output/" + name[:-3] + ".out", "wb") as fh:
                fh.write(out)
    else:
        sys.stdout.buffer.write(out)


main()
