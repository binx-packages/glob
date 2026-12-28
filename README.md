# glob

Patterns for paths, like `src/**/*.bx`, and the rules of `.gitignore`, for [BinX](https://binx-lang.org). On text alone: it looks at no disk and asks for no permission. In PHP these are `fnmatch`, Laravel's `Str::is` and Symfony's `Glob`.

```binx
import glob

print(glob.matches("src/**/*.bx", "src/a/b.bx"))         // true

let images = glob.patterns(["*.png", "*.\{jpg,jpeg}"])   // kept, for many paths
print(images.matches("bagel.jpg"))                       // true
let places = images.which("bagel.jpg")                    // [1]

let rules = glob.rules("*.log\n!keep.log\n/build/")      // a .gitignore
print(rules.ignores("build/app"))                        // true
```

- **Fast**: about 120 ns for a path, and 390 ns for a path and a hundred patterns.
- **`.gitignore` as git reads it**: the same answers as git's own for thousands of random trees.
- **No pattern is slow**, whoever wrote it, so one from a visitor is safe to use.
- **Every alphabet**: `?` is one letter, `é` too, and capitals can count or not.
- **No permission.** To find the files on a disk, take [files](https://github.com/binx-packages/files): it uses this package.

## Installing

```sh
binx add github.com/binx-packages/glob
```

It needs a BinX with private fields.

## Contents

- [What a pattern means](#what-a-pattern-means)
- [One pattern, or many](#one-pattern-or-many)
- [Settings](#settings)
- [.gitignore](#gitignore)
- [Going through folders by yourself](#going-through-folders-by-yourself)
- [Compared with Go, Rust and PHP](#compared-with-go-rust-and-php)
- [Speed](#speed)
- [How it works](#how-it-works)
- [Limits](#limits)
- [Tests](#tests)

## What a pattern means

| | |
|---|---|
| `*` | Any letters of a name, or none. Not `/` |
| `?` | One letter. Not `/` |
| `**/` | Any folders, or none: `**/*.bx` is every one, however deep |
| `/**` at the end | All that is in it, and not the folder itself |
| `[abc]`, `[a-z]`, `[!a-z]` | One of these letters, or none of them |
| `{jpg,png}` | One or the other, with patterns in them if you like |
| `\*` | The star itself |

A pattern is about the whole path: `*.bx` is `main.bx`, and not `src/main.bx`. A star also matches a name that starts with a dot, unless you [say otherwise](#settings).

In a text of BinX, a `{` is written `\{`, and a `\` is `\\`.

## One pattern, or many

`glob.matches(pattern, path)` is for one question. For more, keep the pattern: reading it takes as long as a few hundred questions.

```binx
let page = glob.pattern("pages/**/*.\{html,md}")
print(page.matches("pages/fr/laval.md"))       // true
print(page.could_be_in("pages/fr"))            // true: something in that folder could match
print(page.could_be_in("photos"))              // false: no use in looking there
```

| | |
|---|---|
| `p.matches(path)` | Whether the whole path matches |
| `p.could_be_in(folder)` | Whether something in this folder could |
| `p.split()` | The folder that is written out, and the rest: `"pages"` and `"**/*.{html,md}"`, as `folder` and `rest` |
| `p.plain_text()` | The only text it matches, when it has no star or other sign in it. Else `none` |
| `p.to_text()` | The pattern as you wrote it |

Many at once are read together, and a path is asked about all of them in one go:

```binx
let sorts = glob.patterns(["*.bx", "docs/**", "docs/*.md"])
print(sorts.matches("docs/a.md"))              // true: one of them does
let places = sorts.which("docs/a.md")           // [1, 2]: their places in the list
print(sorts.could_be_in("docs"))               // true
```

`glob.escape(text)` makes a pattern that matches only that text, for a name that somebody typed:

```binx
print(glob.escape("a*b.txt"))                  // a\*b.txt
```

A text that isn't a pattern, as `[a`, fails with `Invalid`, and the message says what is wrong:

```binx
let p = glob.pattern("\{a,b") catch e {
  print(e.message)                             // the pattern "{a,b" can't be read: it has a { without its }...
  return
}
```

## Settings

`matches`, `pattern` and `patterns` take the usual ones. `pattern_with` and `patterns_with` take yours:

```binx
let readme = glob.pattern_with("readme*", glob.Matching(any_case: true))
print(readme.matches("README.md"))             // true
```

| `glob.Matching(...)` | Default | |
|---|---|---|
| `any_case` | `false` | `readme*` is also `README.md`, and `é` is also `É` |
| `star_crosses_folders` | `false` | `*`, `?` and sets match a `/` too: then `*.bx` is every one, however deep |
| `hidden_by_name` | `false` | A star doesn't start a name with a dot, as in a shell. `.*` finds those |
| `braces` | `true` | `{a,b}` means one or the other |
| `escapes` | `true` | `\*` means the star itself |
| `longest` | `10_000` | A pattern can have so many bytes |
| `deepest` | `20` | So many braces can be inside each other |
| `table` | `65_536` | The most memory for one table, in numbers of 8 bytes. With less, many patterns are read sooner and matched more slowly. The answers are the same |

## .gitignore

`glob.rules(text)` reads a text as git does. A path starts where the file with the rules is, and a folder ends with a `/`.

```binx
let rules = glob.rules("*.log\n!keep.log\n/build/")
print(rules.ignores("a/b.log"))                // true
print(rules.ignores("a/keep.log"))             // false
print(rules.ignores("build/x"))                // true: it's in a folder that is ignored
print(rules.ignores("build"))                  // false: a file of that name isn't
match rules.why("a/b.log") {
  some(rule) -> print("line {rule.line}: {rule.text}")      // line 1: *.log
  none -> print("no rule is about it")
}
```

| | |
|---|---|
| `r.ignores(path)` | Whether git leaves it out |
| `r.why(path)` | The rule that decides: `line`, `text`, and `keeps` when it starts with `!`. `none` when no rule is about it |
| `r.all()` | Every rule, in order |

`glob.rules_with(bytes, glob.Reading(...))` takes the file as bytes, since it doesn't have to be UTF-8, and two settings: `any_case` (`false`; git has it on where capitals don't count, as on a Mac) and `table`, as above.

The same rules serve for a `.dockerignore`-like file of your own, or for any list of paths that somebody writes.

## Going through folders by yourself

[files](https://github.com/binx-packages/files) does this for a disk. For folders that are elsewhere (an archive, a bucket, a repository on a server), each folder can have rules of its own. Make a `Level` for each file with rules, from the top down:

```binx
let levels = [
  glob.Level(".gitignore".to_bytes(), 0, glob.rules("*.log")),
  glob.Level("app/.gitignore".to_bytes(), 4, glob.rules("!keep.log"))   // 4: after "app/"
]
print(glob.decide(levels, "app/a.log".to_bytes(), false))       // ignored
print(glob.decide(levels, "app/keep.log".to_bytes(), false))    // kept
```

`decide` says `glob.Ignored`, `glob.Kept` or `glob.Unsaid`. `verdict` takes the same, and gives the `file` and the `rule`, or `none`. The last value is whether the path is a folder, written without its last `/`. Both look at this path alone, so ask about each folder on the way down, and don't go into one that is ignored.

## Compared with Go, Rust and PHP

| | glob | Rust | Go | PHP |
|---|---|---|---|---|
| `*`, `?`, `[a-z]` | yes | globset, glob | doublestar | `fnmatch` |
| `**`, `{a,b}` | yes | globset. glob: no `{a,b}` | doublestar | Symfony's `Glob` |
| Many at once, and which | yes | globset | no | `Str::is`: whether one does |
| Capitals don't count, in every alphabet | yes | globset | doublestar, when it searches a disk | `Str::is` |
| Names with a dot apart | yes | glob | when it searches a disk | `fnmatch`, Symfony's `Glob` |
| A star that crosses folders | yes | globset, glob | no | `fnmatch`, Symfony's `Glob` |
| Escape a text | yes | globset, glob | no | no |
| The folder where a pattern starts | yes | no | doublestar | no |
| Whether something in a folder could match | yes | no | no | no |
| No pattern is slow | yes | globset | no: many braces take longer and longer | not promised |
| `.gitignore` from a text, and which line | yes | ignore | go-gitignore | Symfony's `Gitignore`, without the line |
| Rules of several folders | yes | ignore, on a disk | no | on a disk |
| As a regular expression | no | globset | no | Symfony's `Glob` |

**Beside git**, on 142 of the random trees of the tests, with 1,286 paths and patterns that are odd on purpose: go-gitignore answers 54 differently, ignore 27, and this package none. On everyday files all three agree.

Where doublestar and globset differ, this package does as follows: `a/**` is what is in `a`, and not `a` (as globset), and a set never matches a `/`.

If you come from there:

| There | Here |
|---|---|
| `doublestar.Match(p, path)`, `SplitPattern(p)`, `ValidatePattern(p)` | `glob.matches(p, path)`, `pattern.split()`, `glob.pattern(p)`, which fails |
| `Glob::new(p)?.compile_matcher().is_match(path)` | `glob.pattern(p).matches(path)`. In globset a star crosses folders unless you say `literal_separator(true)`; here it doesn't unless you say so |
| `GlobSetBuilder`, `set.is_match(path)`, `set.matches(path)` | `glob.patterns(list)`, `.matches(path)`, `.which(path)` |
| `ignore.CompileIgnoreLines(...)`, `MatchesPath`, `MatchesPathHow` | `glob.rules(text)`, `.ignores(path)`, `.why(path)` |
| `Gitignore`, `matched_path_or_any_parents(path, is_dir)` | `glob.rules(text)`, `.ignores(path)`, with a `/` at the end of a folder |
| `fnmatch($p, $path, FNM_PATHNAME)` | `glob.matches(p, path)` |
| `Str::is($p, $path)` | `glob.pattern_with(p, glob.Matching(star_crosses_folders: true)).matches(path)` |

## Speed

60,019 paths of a large project, on an Apple M1 with macOS. "Tuned" is `binx build --unchecked`. Three runs of each, taking turns, the best one kept: `bench/run.sh`. Other programs were running, on 8 cores (a load of 15 at the start and 61 at the end), so expect a tenth more or less.

| | glob | glob (tuned) | Go | Rust |
|---|---|---|---|---|
| one pattern (ns a path) | 119 | 119 | 441 | 116 |
| `**/*.bx` (ns a path) | 130 | 145 | 956 | 132 |
| 100 patterns, does one match (ns a path) | 372 | 406 | 25,564 | 1,082 |
| 100 patterns, which match (ns a path) | 481 | 535 | 29,919 | 1,345 |
| a .gitignore of 38 rules (ns a path) | 491 | 556 | 72,256 | 1,240 |
| reading one pattern (µs) | 29 | 22 | - | 18 |
| reading 100 patterns (µs) | 24,870 | 15,592 | - | 1,261 |
| reading the .gitignore (µs) | 1,935 | 1,237 | 413 | 102 |

Go is doublestar 4.10.9 and go-gitignore with Go 1.25.4, Rust is globset 0.4.22 and ignore 0.4.35 with Rust 1.100.1. All of them gave the same answers. A `-` is what doublestar doesn't do: it reads the pattern again for each path.

- **One pattern** takes as long as in Rust, and a quarter of Go's time or less.
- **A hundred patterns and a `.gitignore`** are two to three times as fast as in Rust, and more than sixty times as fast as in Go.
- **Reading is where it's slower**: a hundred patterns take 25 ms, against 1.3 in Rust, and this `.gitignore` 2 ms against 0.1. That's the table being made. Read them once and keep them. A `.gitignore` pays from about 2,500 paths, a hundred patterns from about 35,000.
- **Tuned** reads patterns a third faster, and answers no faster.

## How it works

- A pattern becomes a table, with a row for each place in the pattern: a path is read once, a byte at a time, and never goes back. Many patterns share one table.
- When a table would be too large, patterns that end alike (`.bx`) get one of their own, and then they are cut in halves. A pattern that needs millions of rows by itself is matched without a table, a little more slowly.
- The rules of a `.gitignore` are two sets of patterns: those about a name, and those about a path. The last line that matches decides, and git doesn't look into an ignored folder.

## Limits

- **`/` is what is between two names**, and nothing else. For names of hosts, turn the dots into slashes first: `host.replace(".", "/")` and the pattern `*/example/com`.
- **It gives no regular expression** for a pattern.
- **No `+(a|b)`, `@(a|b)` or `!(a)`**, the extra signs of bash, and no `{1..5}`. `{a,b}` does what the first two are used for most.
- **`[[:alpha:]]` only in `.gitignore`**, where git has it. In a pattern, write `[a-zA-Z]`.
- **Letters that are one for one**: `any_case` doesn't know that `ß` is `SS`. In `.gitignore` only a to z count, and `?` is one byte, as in git.
- **Reading many patterns takes time**: 25 ms for a hundred, twenty times more than globset. Keep them; it pays from about 35,000 paths. For fewer, `glob.Matching(table: 2_000)` reads them in 8 ms, and a path then takes about 1,400 ns instead of 390.

## Tests

`./test.sh` runs the tests and requires every line of the package to run. Some of what they do:

- **git**: 1,000 random trees with random `.gitignore` files, and what `git check-ignore` says about 13,714 paths in them, with and without tables. `tools/git` makes more: 6,000 trees gave the same answers too.
- **doublestar and globset**: 15,263 patterns and paths where both say the same, one at a time and fifty patterns at once. `tools/globs` made 620,000 for a longer run.
- **Capitals**: 1,425 pairs of letters of Unicode 17.
- **Patterns written to be slow**, and 5,000 random ones in each run.

## License

[Apache License, Version 2.0](LICENSE). [NOTICE](NOTICE) names what was made from the work of others.
