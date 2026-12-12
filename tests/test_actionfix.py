"""A quiet sentence must never get the 'hunt' (bloody claw) shot, and the same shot is never used twice in a row."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_short as m
S = [("Wind howling through acacia trees dies out into total, heavy silence.", "hunt"),
     ("It bounds across the sand.", "footprints"),
     ("It vaults over a dorcas gazelle, dropping a glowing bell over its head.", "feed"),
     ("Its glassy flesh traps water, but a single drop of rain dissolves it.", "feed"),
     ("It pounces on the gazelle.", "hunt")]
ss = [{"text": t, "action": a} for t, a in S]
m.fix_hybrid_actions(ss)
acts = [x["action"] for x in ss]
assert acts[0] != "hunt", acts
assert acts[4] == "hunt", acts
assert all(a != b or not a for a, b in zip(acts, acts[1:])), acts
print("ALL ACTION-LABEL CHECKS PASSED")
