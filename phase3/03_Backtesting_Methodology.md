# Backtesting Methodology
Event-driven, chronological; signal on closed bar i, entry bar i+1 open;
intrabar SL/TP ambiguity = SL-first (conservative); spread cost from
actual bar spread_points × spec point (caller-supplied); configurable
slippage; fixed fractional risk (0.25% default research value); one
position at a time; timeout exit. Look-ahead prevented structurally:
strategies receive bars[:i+1] only; HTF bars usable only after close.
