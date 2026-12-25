"""Compares the library with Rust's csv crate."""

import csv
import io
import pathlib
import random
import re
import subprocess
import time

HERE = pathlib.Path(__file__).parent
BUILD = HERE / "build"


def table(count, quoted):
    chance = random.Random(7)
    words = ["north", "harbour", "late", "Zoë", "return", "x"]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["id", "city", "note", "distance", "riders"])
    for index in range(count):
        note = " ".join(chance.choices(words, k=4))
        if quoted:
            note = f'{note}, "{chance.choice(words)}"\n{note}'
        city = chance.choice(["Leeds", "Oslo", "Kraków", "Rio, RJ" if quoted else "Rio"])
        riders = chance.choice(["", "1", "2", "14"])
        writer.writerow([index, city, note, round(chance.uniform(0, 90), 2), riders])
    return out.getvalue()


def cells(count):
    chance = random.Random(7)
    words = ["12", "plain", "a,b", 'say"hi"', "somewhat-longer-text", "Zoë", "0.25"]
    weights = [8, 8, 1, 1, 8, 2, 8]
    return "".join(" ".join(chance.choices(words, weights, k=8)) + "\n" for _ in range(count))


CASES = {
    "Parse plain fields": ("parse", lambda count: table(count, False)),
    "Parse quoted fields": ("parse", lambda count: table(count, True)),
    "Decode records": ("records", lambda count: table(count, False)),
    "Stream one column": ("stream", lambda count: table(count, False)),
    "Write rows": ("write", cells),
}


def output(program, text):
    return subprocess.run([program], input=text, capture_output=True, check=True).stdout


def instructions(program, text):
    command = ["valgrind", "--tool=callgrind", "--callgrind-out-file=/dev/null", program]
    done = subprocess.run(command, input=text, capture_output=True, check=True)
    return int(re.search(rb"Collected : (\d+)", done.stderr).group(1))


def seconds(programs, text):
    best = [float("inf")] * len(programs)
    for _ in range(9):
        for index, program in enumerate(programs):
            start = time.perf_counter()
            output(program, text)
            best[index] = min(best[index], time.perf_counter() - start)
    return best


def main():
    BUILD.mkdir(exist_ok=True)
    manifest = HERE / "rust/Cargo.toml"
    target = ["--target-dir", BUILD / "rust"]
    subprocess.run(["cargo", "build", "-q", "--release", "--manifest-path", manifest, *target], check=True)
    for name in ["parse", "records", "stream", "write"]:
        subprocess.run(["faun", "build", f"--output={BUILD / name}", HERE / f"{name}.fn"], check=True)
    for case, (name, text) in CASES.items():
        ours, theirs = BUILD / name, BUILD / "rust/release" / name
        small, large = (text(count).encode() for count in (5_000, 300_000))
        assert output(ours, large) == output(theirs, large), case
        counts = instructions(ours, small) / instructions(theirs, small)
        mine, rust = seconds([ours, theirs], large)
        print(f"{case}: {counts:.2f} times the instructions, {mine / rust:.2f} times the time")


main()
