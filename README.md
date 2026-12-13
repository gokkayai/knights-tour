# Knight’s Tour

An open knight’s tour visits every square exactly once by legal knight moves.
It can finish anywhere. How does restricting backtracking to equally ranked
candidates affect search effort and success on these Hamiltonian path problems?

Compare fixed-order DFS, greedy Warnsdorff, restricted minimum-degree
backtracking and full degree-ordered DFS. See the [research plan](docs/research_plan.md).

## Installation and tests

From the repository root with Python 3.11 or newer, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
```

## Milestones

- [x] 0. Repository setup and research plan
- [x] 1. Board and independent validator
- [x] 2. Baseline DFS and metrics
- [x] 3. Greedy Warnsdorff
- [x] 4. Restricted Warnsdorff backtracking
- [x] 5. Full heuristic DFS
- [ ] 6. Rectangular boards
- [ ] 7. Benchmark CLI
- [ ] 8. Experiments and figures
- [ ] 9. FastAPI and bounded events
- [ ] 10. Interactive playback
- [ ] 11. Strategy comparison
- [ ] 12. Report and learning notes
- [ ] 13. Final quality assurance
