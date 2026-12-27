# Collection Guide
Chunked downloads (30d bars / 1d ticks), incremental resume from SQLite
collection_state, dedupe on write, bounded memory. Re-running the same
range downloads nothing new. Interrupted runs resume from last stored
timestamp. History depth depends on broker/MT5 availability — completeness
is verified by the quality report, never assumed.
