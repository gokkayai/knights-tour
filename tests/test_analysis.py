from pathlib import Path

import pandas as pd
import pytest

from experiments.analyze import collapse, paired, read, summary
from experiments.study import DESIGN


def test_archived_measurements():
    root = Path("results")
    for part in DESIGN:
        d = read(root, part)
        assert len(d) == {"pilot": 108, "main": 5496, "budget": 1038,
                          "deep": 48, "ties": 2595, "wall": 2076}[part]
        assert (d.nodes <= d.node_limit).all()
        assert (d.solved == (d.max_depth == d.area)).all()
    main = collapse(read(root, "main"))
    pd.testing.assert_frame_equal(summary(main, []), pd.read_csv(root / "overall.csv"),
                                  check_dtype=False, rtol=1e-6)
    assert paired(main, "rwb", "full").outcome.value_counts().to_dict() == {
        "both": 311, "neither": 102, "rwb": 41, "full": 4}
    with pytest.raises(ValueError):
        paired(main.drop(main[main.algorithm == "full"].index[0]), "rwb", "full")
