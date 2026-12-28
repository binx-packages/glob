# Contributing to glob

Thanks for helping! glob is BinX's package for patterns of paths (`src/**/*.bx`) and the rules of `.gitignore`, on text alone.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the pattern or the `.gitignore`, the path, what you expected, `binx --version`). Search the issues first; it may already be there. A security problem (a crash or a hang on a hostile pattern, path or `.gitignore`) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/glob/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests and requires every line of the package to run. Format with `binx fmt`, and say what changed in the README.

Two rules come before all others. **No pattern may be slow**, whoever wrote it: a text is read once, a byte at a time, and nothing goes back to try again. And **the package needs no permission**: `binx check --permissions glob.bx` says that nothing reaches files or the network. What looks at a disk belongs in [files](https://github.com/binx-packages/files).

- A change to `.gitignore` (`ignoring/`) also runs against more trees than the repository has: `python3 tools/git/make.py 6000 7 > tests/data/git.txt`, then `binx test tests/git_test.bx --timeout 60000`, and back to the file that was there. When git and the package differ, git is right.
- A change to patterns (`patterns/`) does the same with `tools/globs`, which says at its top how to run it.
- A change that touches speed comes with the numbers of `bench/run.sh` before and after.

The files of `tests/data/` and `patterns/cases.bx` are written by the programs in `tools/`. Don't edit them by hand.

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
