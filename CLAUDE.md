# CSV

Follow [Faun's style guide](https://github.com/faun-lang/faun/blob/main/docs/STYLE.md)
for the API, its documentation and its `expect` examples.

Before a commit:

```sh
faun test src/csv.fn
faun docs src/csv.fn -o site --deny-warnings
faun build -o convert examples/convert.fn && faun build -o totals examples/totals.fn
git clone https://github.com/sineemore/csv-test-data ../csv-test-data
python3 tests/check.py ./convert ./totals ../csv-test-data
```

Where the natural spelling runs slowly, report it to the compiler and keep the
spelling. `python3 libraries/run.py csv` in a checkout of
[benchmarks](https://github.com/faun-lang/benchmarks) beside this one shows what a
change costs.
