# Benchmarks

The library against Rust's [csv](https://docs.rs/csv) crate. Both sides build the
same values and print the same totals.

`python3 run.py` makes the inputs, checks that both print the same and writes the
ratios of their instructions and times. It needs `faun`, `cargo` and `valgrind`.
