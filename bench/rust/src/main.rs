//! The same work as speed.bx, with what Rust programs use for it.

use ignore::gitignore::{Gitignore, GitignoreBuilder};
use std::time::{Duration, Instant};
use std::{env, fs};

fn timed(what: &str, times: usize, things: usize, mut work: impl FnMut() -> usize) {
    let (mut best, mut count) = (Duration::MAX, 0);
    for _ in 0..times {
        let start = Instant::now();
        count = work();
        best = best.min(start.elapsed());
    }
    println!("{what}|Rust|{}|{count}", best.as_nanos() as f64 / things as f64);
}

fn each(what: &str, paths: &[&str], ask: impl Fn(&str) -> bool) {
    timed(&format!("{what} (ns a path)"), 5, paths.len(), || paths.iter().filter(|p| ask(p)).count());
}

fn glob(p: &str) -> globset::Glob {
    globset::GlobBuilder::new(p).literal_separator(true).build().unwrap()
}

fn set(lines: &str) -> globset::GlobSet {
    let mut all = globset::GlobSetBuilder::new();
    for line in lines.lines() {
        all.add(glob(line));
    }
    all.build().unwrap()
}

fn rules(lines: &str) -> Gitignore {
    let mut all = GitignoreBuilder::new("");
    for line in lines.lines() {
        all.add_line(None, line).unwrap();
    }
    all.build().unwrap()
}

fn main() {
    let folder = env::args().nth(1).unwrap();
    let read = |name: &str| fs::read_to_string(format!("{folder}/{name}")).unwrap();
    let text = read("paths.txt");
    let paths: Vec<&str> = text.lines().collect();
    let long = "**/order*/*_{tax,mail}[0-9].bx";
    let (patterns, lines) = (read("patterns.txt"), read("rules.txt"));

    let one = glob(long).compile_matcher();
    each("one pattern", &paths, |p| one.is_match(p));
    let short = glob("**/*.bx").compile_matcher();
    each("`**/*.bx`", &paths, |p| short.is_match(p));
    let many = set(&patterns);
    each("100 patterns, does one match", &paths, |p| many.is_match(p));
    timed("100 patterns, which match (ns a path)", 5, paths.len(), || paths.iter().map(|p| many.matches(p).len()).sum());
    let all = rules(&lines);
    each("a .gitignore of 38 rules", &paths, |p| all.matched_path_or_any_parents(p, false).is_ignore());

    timed("reading one pattern (µs)", 50, 1000, || glob(long).compile_matcher().is_match("") as usize);
    timed("reading 100 patterns (µs)", 10, 1000, || set(&patterns).is_match("") as usize);
    timed("reading the .gitignore (µs)", 10, 1000, || rules(&lines).num_ignores() as usize * 0);
}
