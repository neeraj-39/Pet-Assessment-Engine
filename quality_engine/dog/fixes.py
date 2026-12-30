"""What-if comparison of three fixes for Ayden. Nothing here changes the engine: the numbers are worked out on a copy of his answers.

The minutes and the peer change are TEST VALUES. They only show how far each fix could move the score. Real values need a US source and Dr. Anil's approval.
"""
from engine.dog import rubric
from . import runs

TEST_TARGETS = (60, 45, 30, 20)
TEST_PEER_DROP = 5


def points_lost(run):
    """[(reason, overall points)] for every point between the healthy peer and this dog, biggest first."""
    tw = sum(rubric.WEIGHTS[k] for k in run.areas)
    names = {"hygiene": "brushing, nails, ears", "activity target": "activity below target"}
    rows = [(names.get(r, r), round(p * rubric.WEIGHTS[k] / tw, 2)) for k, by in run.penalties.items() for r, p in by.items()]
    return sorted(rows, key=lambda x: -x[1])


def with_target(run, minutes):
    s = rubric.main(dict(run.raw["rubric_answers"], activity_target_min=minutes))
    return {"minutes": minutes, "activity": s["areas"]["activity"]["score"], "overall": s["overall"], "gap": s["gap"]}


def with_lower_peer(run, drop):
    """The engine starts each area AT the peer score and takes points off. So lowering the peer also lowers the dog."""
    tw = sum(rubric.WEIGHTS[k] for k in run.areas)
    peer = {k: rubric.PEER[k] - drop for k in run.areas}
    dog = {k: max(0, peer[k] - sum(run.penalties[k].values())) for k in run.areas}
    return tuple(rubric.rnd(sum(x[k] * rubric.WEIGHTS[k] for k in x) / tw) for x in (dog, peer))


def lifespan_line(run):
    lo, hi = runs.lifespan(run.answers["breed"])
    y = run.months // 12
    return f"{y} is past the usual {lo}-{hi} years for this breed" if y > hi else None


def compare():
    me = runs.Run(runs.ayden())
    dog, peer = with_lower_peer(me, TEST_PEER_DROP)
    return {"now": {"overall": me.overall, "peer": me.peer, "gap": me.peer - me.overall, "areas": me.areas, "band": me.band, "target": me.target},
            "lost": points_lost(me), "targets": [with_target(me, t) for t in TEST_TARGETS],
            "peer_in_engine": {"overall": dog, "peer": peer, "gap": peer - dog}, "peer_shown_only": {"overall": me.overall, "peer": me.peer - TEST_PEER_DROP, "gap": me.peer - TEST_PEER_DROP - me.overall},
            "line": lifespan_line(me)}
