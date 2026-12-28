//! Reads the lines of ../go and keeps those that globset answers the same way.
//! The few others go to stderr: there is more than one right answer for them, and
//! tests/patterns_test.bx says which one is this package's.

use std::io::{BufRead, BufWriter, Write, stdin, stdout};

fn main() {
    let mut out = BufWriter::new(stdout().lock());
    let mut last = (String::new(), None);
    for line in stdin().lock().lines() {
        let line = line.unwrap();
        let mut parts = line.split('\t');
        let (pattern, path, yes) = (parts.next().unwrap(), parts.next().unwrap(), parts.next().unwrap());
        // A set with `!` takes one byte in globset, and not one letter.
        if !path.is_ascii() && (pattern.contains("[^") || pattern.contains("[!")) {
            continue;
        }
        if last.0 != pattern {
            let glob = globset::GlobBuilder::new(pattern).literal_separator(true).empty_alternates(true).build();
            last = (pattern.to_string(), glob.ok().map(|g| g.compile_matcher()));
        }
        match &last.1 {
            Some(m) if m.is_match(path) == (yes == "1") => writeln!(out, "{line}").unwrap(),
            Some(_) => eprintln!("{line}"),
            None => eprintln!("{line}\tnot a pattern"),
        }
    }
}
