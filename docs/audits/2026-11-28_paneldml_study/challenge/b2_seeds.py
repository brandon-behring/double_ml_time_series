"""Part B.2 - seeds (protocol section 5) against run.py's seeds()."""
import numpy as np

from common import CELL_INDEX, load_harness

H = load_harness()
print("order of cells in run.py:", [c[0] for c in H.CELLS])
print("sizes and replications:", [(c[0], c[1], c[3]) for c in H.CELLS])
assert [c[0] for c in H.CELLS] == list(CELL_INDEX)

data_states, learner_states, learner_seeds, keys = [], [], [], []
mismatch = 0
for ci, (cell, sizes, _, reps) in enumerate(H.CELLS):
    for N in sizes:
        for r in range(reps):
            ss = np.random.SeedSequence(20261127, spawn_key=(ci, N, r))  # protocol text
            d, l = ss.spawn(2)
            rng, seed = H.seeds(ci, N, r)
            mine = np.random.default_rng(d)
            mismatch += int(seed != int(l.generate_state(1)[0]))
            mismatch += int(not np.array_equal(mine.standard_normal(4), rng.standard_normal(4)))
            data_states.append(tuple(d.generate_state(4)))
            learner_states.append(tuple(l.generate_state(4)))
            learner_seeds.append(seed)
            keys.append((cell, N, r))
n = len(keys)
print("(cell, N, replication) triples:", n, "(expected 12*1000 + 20 = 12020)")
print("harness seeds() differs from the protocol's construction in", mismatch, "checks")
print("distinct 128-bit data seeds:", len(set(data_states)), "of", n)
print("distinct 128-bit learner seeds:", len(set(learner_states)), "of", n)
print("data seed equal to any learner seed:", len(set(data_states) & set(learner_states)))
ls = np.array(learner_seeds)
u, cnt = np.unique(ls, return_counts=True)
print("distinct 32-bit learner random_state values:", len(u), "of", n, "(a birthday collision of 32-bit words would be harmless: the data differ)")
print("learner seed range:", ls.min(), ls.max(), " all < 2**32:", bool((ls < 2**32).all()))
# the same triple in two groups gives the same data: seeds() is a pure function of (cell, N, r)
a = H.draw("twoway", 160, H.seeds(4, 160, 123)[0])
b = H.draw("twoway", 160, H.seeds(4, 160, 123)[0])
print("draw() is a pure function of the seed:", all(np.array_equal(a[k], b[k]) for k in a))
# first replications of two cells with equal N do not share data
p = H.draw("quadratic", 160, H.seeds(1, 160, 0)[0])
q = H.draw("uncorrelated", 160, H.seeds(3, 160, 0)[0])
w = H.draw("quadratic", 80, H.seeds(1, 80, 0)[0])
print("quadratic-160 r0 vs uncorrelated-160 r0 share x[0]:", p["x"][0, 0] == q["x"][0, 0], "; quadratic-160 vs quadratic-80:", p["x"][0, 0] == w["x"][0, 0])
