"""P3.0 observers: Presence, Place and Neighbouring Shots are three SEPARATE checks; a shared generic word is not proof; placement/cooldown rules unchanged."""
import os, sys, pathlib, importlib.util, io, contextlib
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ms", HERE / "make_short.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
S = lambda t, **k: dict(text=t, **k)
H = lambda t, **k: dict(text=t, speaker="host", **k)
def mk(sents, hosts):
    sc = [{"kind": "open", "dur": 5}] + [{"kind": "scene", "dur": 3, "si": i, "host": i in hosts} for i in range(1, len(sents) - 1)] + [{"kind": "hold", "dur": 3}]
    return sc
def gate(sents, hosts, place=""):
    sc = mk(sents, hosts); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): n = ms.gate_hosts(sc, sents, place)
    return sc, buf.getvalue()

base = [S("The forest hides something old."), H("We were camping at the edge of the forest that night."), S("A tall shadow crossed the treeline slowly."),
        H("We watched the campfire die as the shadow reached the treeline."), S("Nobody slept after that."), S("The shadow was never found."), S("The end.")]

# ---- the three checks, each on its own
for i in (3,):
    ok_, rep = ms.host_context(base, i, "Black Forest")
    check("fully established: all three checks pass and are reported separately", ok_ and set(rep) == {"presence", "place", "shots"} and all(v[0] for v in rep.values()))
s = [dict(x) for x in base]; s[1] = S("Something about that night."); s[1]["speaker"] = "host"
ok_, rep = ms.host_context(s, 3, "Black Forest")
check("PRESENCE fails alone when no host line says they were there (place and shots still pass)", (not ok_) and not rep["presence"][0])
s = [dict(x) for x in base]; s[3] = H("We watched it vanish; the whole thing felt strange.")
ok_, rep = ms.host_context(s, 3, "Black Forest")
check("SHOTS fails alone when the line shares nothing strong with neighbours", (not ok_) and rep["presence"][0] and not rep["shots"][0])
s = [S("The canyon walls hum at dusk."), H("We were staying in town that week."), S("A pale rider crossed the ridge slowly."),
     H("We watched the pale rider cross the ridge."), S("It left no tracks."), S("The end."), S("The end.")]
ok_, rep = ms.host_context(s, 3, "Red Canyon")
check("PLACE fails alone: presence and shots pass but nothing ties them to the story place", (not ok_) and rep["presence"][0] and rep["shots"][0] and not rep["place"][0])
# ---- generic shared words are not strong evidence
s = [S("Everything was quiet tonight."), H("We were camping near the forest."), S("Something moved in the night."), H("We saw something move in the night."), S("Nobody slept."), S("The end."), S("The end.")]
ok_, rep = ms.host_context(s, 3, "forest")
check("a shared generic word ('something', 'night') is not accepted as story connection", not rep["shots"][0])
# ---- gate_hosts end to end + log keeps the checks apart
sc, log = gate(base, {3}, "Black Forest")
check("established observers are kept", sc[3]["host"] is True and "Presence:" in log and "Place:" in log and "Shots:" in log)
s = [dict(x) for x in base]; s[3] = H("We watched it vanish; the whole thing felt strange.")
sc, log = gate(s, {3}, "Black Forest")
check("failed observers are removed and the log names each check with ok/FAIL", sc[3]["host"] is False and "Shots [FAIL]" in log and "Presence [ok]" in log and "Place [" in log)
sc, log = gate([S("a"), S("Wait, WHAT?!"), S("b"), S("c"), S("d")], {1}, "x")
check("a bare reaction line is removed", sc[1]["host"] is False)
# ---- placement + cooldown unchanged
sc, _ = gate([S("The forest hides something old."), H("We were camping at the edge of the forest, watching the treeline."), S("Treeline shadows moved."), S("end"), S("end")], {1}, "forest")
check("an observer line cannot vouch for its own presence", ms.host_context([S("a"), H("We watched the lake shore mist."), S("Mist on the lake shore.")], 1, "lake")[1]["presence"][0] is False)
check("never the first picture after the opening", sc[1]["host"] is False)
two = [S("The lake is quiet."), H("We were camping beside the lake that week."), S("Mist covered the lake."),
       S("Mist crept over the lake shore."), H("We watched the mist crawl across the lake shore."), S("The lake dimmed."), S("Mist covered the lake again."), H("We watched the lake covered by mist again."), S("end"), S("end")]
sc, _ = gate(two, {4, 7}, "lake")
sc2, _ = gate(two, {4, 6}, "lake")
check("cooldown: a second observer shot two scenes after the first is removed (first kept)", sc2[4]["host"] is True and sc2[6]["host"] is False)
check("cooldown: with enough distance both are kept", sc[4]["host"] is True and sc[7]["host"] is True)
sc, _ = gate([S("The lake is quiet."), S("Mist."), S("Mist covered the lake."), H("We were camping beside the lake, watching the mist."), S("end")], {3}, "lake")
check("never the last picture before the closing hold", sc[3]["host"] is False)
sc = mk([S("I saw it."), S("x"), S("y")], set())
check("scenes without a host flag are untouched", ms.gate_hosts(sc, [S("I saw it."), S("x"), S("y")], "") == 0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
