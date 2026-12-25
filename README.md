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

The library reads the format in RFC 4180. It also accepts any line ending, blank
lines, and the byte order mark that Excel writes.

A quote in the wrong place is an error, as it is in Go and Gleam. Some parsers
guess what was meant, and a wrong guess can move text into another column or row
without anyone noticing.

With named columns, a row with too many or too few fields is an error that gives
its line number. `parse` accepts rows of any size.

You decode a row with an ordinary function. Elm has decoder values that you
combine, but Faun can't store functions, and `?` already stops at the first
failure.

CSV can't tell an empty text from a missing one, so you choose. `get` returns
`""` for an empty field, and `parse_optional` returns `Error(Missing)`.

You can choose between four separators, and there are no other options. The
separator has its own type, so you can't pass one that wouldn't work, such as a
quote.

The library doesn't trim or change the text of a field, even when a spreadsheet
would run it as a
[formula](https://owasp.org/www-community/attacks/CSV_Injection), such as
`=1+1`. If you write a file from other people's text and someone may open it in
a spreadsheet, check for those first.

Errors are tags, so you can combine them with your own errors and print them.
The errors for a stray quote, an invalid field or the wrong number of fields
have a line number.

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
