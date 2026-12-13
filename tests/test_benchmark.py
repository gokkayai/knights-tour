import csv
import json

import pytest

from experiments.benchmark import arguments, main


def test_paired_runs(tmp_path):
    main(["--boards", "1x1", "3x4", "--all-starts", "--seeds", "1", "2",
          "--nodes", "1", "20", "--reps", "2", "--out", str(tmp_path)])
    config = json.loads((tmp_path / "metadata.json").read_text())
    assert config["python"] and config["config"]["seeds"] == [1, 2]
    with (tmp_path / "runs.csv").open() as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == 13 * 2 * 2 * 2 * 4
    assert rows[0]["algorithm"] != rows[4]["algorithm"]
    assert {r["valid"] for r in rows} == {"True", "False"}
    for row in rows:
        assert int(row["nodes"]) <= int(row["node_limit"])
        assert (row["status"] == "SOLVED") == (row["valid"] == "True")


@pytest.mark.parametrize("flags", ["--boards 0x4", "--boards 3x4 --starts 3,0",
                                   "--nodes -1", "--seconds nan", "--seeds 3 3"])
def test_invalid_config(flags):
    with pytest.raises(SystemExit):
        arguments(flags.split())
