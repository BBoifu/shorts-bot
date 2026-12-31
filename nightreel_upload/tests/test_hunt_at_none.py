"""Regression: 'Cryptid encounter' + a non-hunt action sets hunt_at = None; build_main must not do hunt_at + 1.
Static check (the build itself needs the full render path): every arithmetic use of hunt_at in make_short.py
must sit in a boolean test that also contains `hunt_at is not None`, or in a function that guards it."""
import ast, pathlib, sys
SRC = pathlib.Path(__file__).resolve().parent.parent / "make_short.py"
tree = ast.parse(SRC.read_text())
PASS = FAIL = 0
def check(name, ok):
    global PASS, FAIL
    if ok: PASS += 1; print("PASS", name)
    else: FAIL += 1; print("FAIL", name)

def has_guard(node):
    return "hunt_at is not None" in ast.unparse(node)

parents = {}
for n in ast.walk(tree):
    for c in ast.iter_child_nodes(n): parents[c] = n
uses = [n for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.left, ast.Name) and n.left.id == "hunt_at"]
check("found hunt_at arithmetic uses", len(uses) >= 3)
for u in uses:
    # nearest enclosing BoolOp/If test that is guarded
    cur, ok = u, False
    while cur in parents:
        cur = parents[cur]
        if isinstance(cur, ast.BoolOp) and has_guard(cur): ok = True; break
        if isinstance(cur, ast.If) and has_guard(cur.test): ok = True; break
        if isinstance(cur, ast.FunctionDef): break
    check(f"hunt_at arithmetic at line {u.lineno} is guarded against None", ok)
# the exact crashing line from the Cryptid case
line = [l for l in SRC.read_text().splitlines() if "REPLAY_RX, _low" in l and "hunt_at" in l]
check("replay line guards hunt_at None", bool(line) and "hunt_at is not None" in line[0])
print(f"{PASS} PASS, {FAIL} FAIL"); sys.exit(1 if FAIL else 0)
