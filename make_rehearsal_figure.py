"""Example of the run 5 figure, on made-up data: docs/run5_rehearsal.png."""
import numpy as np

import predict_bench as pb
import run_gate18 as g

if __name__ == "__main__":
    rng = np.random.default_rng(18)
    rig = g.replace(pb.ab.rig_from(g.META), Rc=0.020)
    rp, off = g.RP + rng.normal(0, 5e-4, 3), rng.normal(0, 0.1, 4)
    frozen = pb.freeze([g.log(rig, k, g.RHOC, rp, [{"hours": 5, "watts": 3.0}], rng, 1.0, off) for k in (0.27, 0.28, 0.29)], [g.META] * 3, g.STEPS)
    s = pb.score(frozen, g.log(rig, 0.29, g.RHOC, rp, g.STEPS, rng, 1.0, off))
    pb.figure(frozen, s, g.ROOT / "docs" / "run5_rehearsal.png", "REHEARSAL WITH MADE-UP DATA. Nothing here is measured. Sand 0.28 W/mK, contact 0.020 m2K/W, random errors as in Gate 18.")
    print(s["worst_pct_of_peak"], s["inside_band_pct"])
