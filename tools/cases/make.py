#!/usr/bin/env python3
"""Writes what this package knows about capitals, from Python's Unicode tables:

    python3 tools/cases/make.py

patterns/cases.bx gets the table, tests/data/cases.txt every pair, one a line.
Letters that aren't one for one both ways (as the German sharp s) are left out.
"""
import os
import unicodedata

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEAD = '''/*
  cases: the capital of a small letter, and the small one of a capital. BinX's
  `lower` and `upper` change a to z only.

  tools/cases/make.py wrote this file, from the tables of Unicode VERSION.
*/

// Three numbers for each stretch of letters: the first capital, the last one, and
// how far the small one is. 1: capitals and small ones take turns.
let STRETCHES = [
ROWS
]

// The same letter in the other case, or `c` itself when it has none.
fn other(c: Int) -> Int {
  for twin in both([c, c]) {
    if twin != c {
      return twin
    }
  }
  c
}

// These letters (low, high, low, high...) and after them the same ones in the
// other case.
fn both(ranges: List[Int]) -> List[Int] {
  var out = ranges
  for k in 0..ranges.len() / 2 {
    let low = ranges[k * 2]
    let high = ranges[k * 2 + 1]
    for i in 0..STRETCHES.len() / 3 {
      let first = STRETCHES[i * 3]
      let last = STRETCHES[i * 3 + 1]
      let far = STRETCHES[i * 3 + 2]
      if far == 1 {
        let from = low > first ? low : first
        let to = high < last + 1 ? high : last + 1
        if from <= to {
          // The pair of each, whichever of the two is there.
          out.push(from - (from - first) % 2)
          out.push(to + 1 - (to - first) % 2)
        }
        continue
      }
      let from = low > first ? low : first
      let to = high < last ? high : last
      if from <= to {
        out.push(from + far)
        out.push(to + far)
      }
      let small = low > first + far ? low : first + far
      let end = high < last + far ? high : last + far
      if small <= end {
        out.push(small - far)
        out.push(end - far)
      }
    }
  }
  out
}
'''


def main():
    pairs = []
    for code in range(0x110000):
        letter = chr(code)
        small = letter.lower()
        if len(small) == 1 and small != letter and small.upper() == letter:
            pairs.append((code, ord(small)))
    runs = []
    for large, small in pairs:
        far = small - large
        if runs and runs[-1][2] == far and large - runs[-1][1] == (2 if far == 1 else 1):
            runs[-1][1] = large
        else:
            runs.append([large, large, far])
    rows, line = [], " "
    for a, b, far in runs:
        text = f" {a:#x}, {b:#x}, {far},"
        if len(line) + len(text) > 88:
            rows.append(line)
            line = " "
        line += text
    rows.append(line.rstrip(","))
    with open(os.path.join(HERE, "patterns/cases.bx"), "w") as f:
        f.write(HEAD.replace("VERSION", unicodedata.unidata_version).replace("ROWS", "\n".join(rows)))
    with open(os.path.join(HERE, "tests/data/cases.txt"), "w") as f:
        for large, small in pairs:
            f.write(f"{chr(large)} {chr(small)}\n")


main()
