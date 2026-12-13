# Experiment archive

All six directories contain one CSV row per search plus JSON configuration
and environment. The measured solver and CLI revision was 8c5c664. The
study driver and analysis were added with this archive. There are no traces.
The pilot took 0.72 s including launch, with 0.593 s in timed traversal.
Main, budget, deep, ties and wall took approximately 44, 8, 1, 6 and 7 s
respectively. Machine load affects timings.

The main matrix pairs all 458 starts per solver at 10,000 visits.
Overall, boards, success_only and the pair files use one row per start
and solver after taking the median of three runtimes. Timing summarizes
within-start ranges in ms. In paired files a and b follow filename order,
delta is a minus b and both denotes joint success. The *_both tables
summarize the two solvers on that subset. Locations exclude parity-incompatible
starts on squares. Centre means the middle one or four squares. Edges
exclude corners and interior excludes the centre.

Budget, ties and wall use all starts on 3×8, 4×6, 5×5, 6×6 and 8×8.
Deep extends only 3×8 to one million visits. Seed −1 in processed data
denotes fixed order. Wall summarizes attempts at 10 ms (three measurements
of each start, dependent observations). Fractions are in [0,1] except
coverage_pct, which is a percentage. Figures use the same tables and
per-start records. See experiments/study.py for exact configurations.
