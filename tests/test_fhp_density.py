import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as g
import fhp_four as four
import fhp_pair_closure_long_lag as db
import fhp_triplet_closure as fa


class Closure(unittest.TestCase):
    def test_density(self):
        for d, p, t in [
            (.125, [.553358645644673, 1.873647923882649], [.611095656320414, 2.189101294570349]),
            (.375, [.062702373999371, .126409939957035], [.076348939305905, .155997228505211]),
        ]:
            m = g.model(d)
            b = m.boltzmann()
            for f, expected in [(m.pair, p), (m.prediction, t)]:
                c = f(8, 64)
                np.testing.assert_allclose(c[:3], b[:3], atol=1e-14, rtol=0)
                np.testing.assert_allclose((c-b)[3:].cumsum()[[13, 61]], expected,
                                           atol=2e-13, rtol=0)

    def test_default(self):
        np.testing.assert_array_equal(g.model().prediction(6, 64), fa.prediction(6, 64))
        np.testing.assert_array_equal(g.model().pair(6, 64), db.prediction(6, 64))

    def test_four(self):
        for j, f in [(2, db.prediction), (3, fa.prediction)]:
            np.testing.assert_allclose(four.projected(6, j), f(6, 64), atol=1e-14, rtol=0)
        c = four.projected(4, 4, 16)
        self.assertAlmostEqual(c[16], .0493267, places=7)

    def test_cf(self):
        x = np.tile(g.model(.125).boltzmann(), (2, 2, 1))
        x[:, :, 3] += g.TARGET[0]
        x[:, :, 64] += g.TARGET[1] - g.TARGET[0]
        rows = [(i, g.TICKS, a) for i, a in enumerate(x)]
        with patch.object(g, "IDS", (0, 1)):
            self.assertEqual(g.analyse(rows, False)["verdict"], "CONFIRM")
            x[:, :, 16] -= .003
            self.assertEqual(g.analyse(rows, False)["verdict"], "REFUTE")
            x[:, :, 0] += .002
            self.assertEqual(g.analyse(rows, False)["verdict"], "INCONCLUSIVE")
