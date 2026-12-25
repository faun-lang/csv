"""Checks the convert and totals examples, built, against Python's csv module on
random text, and against the files of github.com/sineemore/csv-test-data.

    tests/check.py CONVERT TOTALS CSV_TEST_DATA
"""

import collections
import csv
import io
import json
import pathlib
import random
import re
import subprocess
import sys

CONVERT, TOTALS, SUITE = sys.argv[1:]
FIELD = r'(?:"(?:[^"]|"")*"|[^",\r\n]*)'
VALID = re.compile(rf"(?:{FIELD}(?:,{FIELD})*(?:\r\n|\r|\n|\Z))*\Z")

csv.field_size_limit(1 << 30)


def run(*command, text):
    return subprocess.run(command, input=text.encode(), capture_output=True)


def rows(text, separator):
    # A blank line is no row, as in the library.
    lines = io.StringIO(text, newline="")
    return [row for row in csv.reader(lines, delimiter=separator, strict=True) if row]


def check(text, valid, expected=None):
    done = run(CONVERT, "comma", "tab", text=text)
    if (done.returncode == 0) != valid:
        sys.exit(f"{text!r} should {'pass' if valid else 'fail'}: {done.stderr}")
    if valid:
        found = rows(done.stdout.decode(), "\t")
        if found != (rows(text, ",") if expected is None else expected):
            sys.exit(f"{text!r} read as {found}")
        again = run(CONVERT, "tab", "comma", text=done.stdout.decode())
        if rows(again.stdout.decode(), ",") != found:
            sys.exit(f"{text!r} written as {again.stdout}")


chance = random.Random(1)
valid = 0
for _ in range(4000):
    text = "".join(chance.choices(["a", "é", " ", ",", '"', '""', "\n", "\r\n", "\r", "\t"], k=chance.randrange(12)))
    valid += VALID.match(text) is not None
    check(text, VALID.match(text) is not None)
print(f"4000 random texts agree, {valid} of them valid")

files = 0
for path in sorted(pathlib.Path(SUITE, "csv").glob("*.csv")):
    text = path.read_bytes().decode()
    # Wrong headers and sizes are not errors of `parse`.
    if not path.name.startswith("bad-header"):
        answer = pathlib.Path(SUITE, "json", path.stem + ".json")
        expected = None
        if answer.exists():
            expected = json.loads(answer.read_text())
            if expected and isinstance(expected[0], dict):
                expected = [list(expected[0]), *(list(row.values()) for row in expected)]
            # This library skips blank lines.
            expected = [row for row in expected if row != [""]]
        if path.name == "header-no-rows.csv":
            expected = [["foo", "bar", "baz"]]
        check(text, answer.exists(), expected)
        files += 1
print(f"{files} files of the suite agree")

# Files of several chunks, whose quoted fields and breaks fall across them.
for _ in range(20):
    totals = collections.Counter()
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator=chance.choice(["\n", "\r\n"]))
    writer.writerow(["note", "amount", "region"])
    for _ in range(chance.randrange(5_000)):
        note = "".join(chance.choices(["word", "é", ",", '"', "\n", "\r\n"], k=chance.randrange(40)))
        region, amount = chance.choice(["north", "south", 'the\n"east"']), chance.randrange(1000)
        totals[region] += amount
        writer.writerow([note, amount, region])
    done = run(TOTALS, text=out.getvalue())
    found = rows(done.stdout.decode(), ",")[1:]
    if found != [[region, str(total)] for region, total in totals.items()]:
        sys.exit(f"totals: {found}, not {totals}: {done.stderr}")
print("20 large files agree")
