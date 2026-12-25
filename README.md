# csv

CSV for [Faun](https://github.com/faun-lang/faun): read rows by the names of
their columns, from text or from a stream of any size, and write rows as text.

```ruby
import csv {parse_rows, Row}

Person = {name: Str, age: Nat, email: Result(Str, [Missing])}

person : Row -> Result(Person, _)
person(row) -> Ok({
  name: row.get("name")?,
  age: row.parse("age", Nat.from_str)?,
  email: row.parse_optional("email", Ok)?,
})

people : Str -> Result(List(Person), _)
people(text) -> parse_rows(text, Comma, FromHeader)?.try_map(person)

expect people("name,age,email\nAda,36,ada@example.org\nBo,7,\n") == Ok([
  {name: "Ada", age: 36, email: Ok("ada@example.org")},
  {name: "Bo", age: 7, email: Error(Missing)},
])
expect people("name,age,email\nAda,x,\n")
  == Error(Invalid({line: 2, column: "age", text: "x", reason: Malformed}))
```

`map` in place of `try_map` keeps every row's result, to report all the
mistakes in a file at once.

`parse` and `encode` work with plain lists of fields, without a header:

```ruby
import csv {encode, parse}

expect parse("a,\"b, c\"\n", Comma) == Ok([["a", "b, c"]])
expect encode([["a", "b, c"]], Semicolon) == "a;b, c\n"
```

`try_fold_rows!` reads a stream without keeping it in memory, as
[`examples/totals.fn`](examples/totals.fn) does.
[`examples/convert.fn`](examples/convert.fn) turns CSV into TSV and back.

## Which to use

- **`parse_rows`** for text with named columns, or whose columns you can name.
  Read a file with `read_text!`, and decode bytes with `Str.from_utf8`.
- **`try_fold_rows!`** for a file too large for memory, or a connection. It reads
  bytes and checks that they are UTF-8.
- **`parse`** for rows of different sizes, or without names.

## Decisions

- **The format is RFC 4180's,** and any line ending, blank lines and the byte
  order mark that Excel writes are accepted as well.
- **A stray quote is an error,** as in Go and Gleam. Other parsers guess, and a
  wrong guess moves text into another column or row without a word.
- **Named columns need rows of one size.** A row with a field too many or too few
  is an error with its line. `parse` returns rows of any size.
- **A decoder is a function of a row.** Elm's decoders are values to combine. Faun
  stores no functions, and `?` already stops at the first failure.
- **The caller says what an empty field means.** CSV cannot tell an empty text from
  a missing one. `get` returns `""`, and `parse_optional` returns
  `Error(Missing)`.
- **There are four separators and no other options.** The type rules out one that
  could not work, such as a quote.
- **Nothing is trimmed or changed.** That includes a field that a spreadsheet would
  run as a [formula](https://owasp.org/www-community/attacks/CSV_Injection), such as
  `=1+1`. Check those before you write a file from other people's text for someone
  to open in a spreadsheet.
- **Errors are tags with a line,** so they join a caller's own and read well when
  printed.

## Beside Rust's csv crate

The time this library takes as a multiple of the time
[csv](https://docs.rs/csv) takes, so below 1 is faster. The
[benchmarks](https://github.com/faun-lang/benchmarks) repository has the
programs, in `libraries/csv`. Rust is built with link-time optimization.

| Case                   | Faun / Rust |
| ---------------------- | ----------- |
| Parse plain fields     | 0.55x       |
| Parse quoted fields    | 0.67x       |
| Decode records         | 0.82x       |
| Stream one column      | 1.6x        |
| Encode rows            | 1.9x        |

## How to add to your project

Each [release](https://github.com/faun-lang/csv/releases)'s notes give the line
to add to your package's `uses`.

## Releasing

Push a version tag. The release workflow tests the library, bundles it,
publishes the bundle on the tag's release, and publishes the documentation to
GitHub Pages. A breaking change raises the minor version, and anything else the
patch version.

## License

[Zero-Clause BSD](LICENSE), as Faun is.
