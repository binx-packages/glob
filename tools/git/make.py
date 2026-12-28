#!/usr/bin/env python3
"""Asks git which paths it ignores, in random trees with random .gitignore files.

    python3 tools/git/make.py 3000 1 > tests/data/git.txt

The first number is how many trees, the second one the seed. Each line is one
tree, as JSON: {"any_case": bool, "ignore": {folder: text}, "paths": [[path,
answer]]}. A folder's path ends with "/". The answer is "" when no rule is about
the path, else "folder:line", with a "!" before it when the rule keeps the path.
Bytes are written as the letters U+0000 to U+00FF, since they may not be text.
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

NAMES = [b"a", b"b", b"ab", b"abc", b"foo", b"bar", b"foo.txt", b"bar.log", b".env", b"a b", b"x.o",
         "é".encode(), b"[x]", b"a-c", b"B", b"Foo.TXT", b"b ", b"a*", b"#c", b"!d", b"foobar", b"aXb", b"build", b"1"]

PIECES = [b"*", b"*", b"*", b"?", b"**", b"/", b"/", b"**/", b"/**", b"/**/", b"a", b"b", b"foo", b"bar", b".txt",
          b".log", b"[a-c]", b"[!a-c]", b"[^b]", b"[ab]", b"[]x]", b"[a\\-c]", b"[[:alpha:]]", b"[[:upper:]]",
          b"[[:space:]]", b"[[:digit:]b]", b"[[:nope:]]", b"[[:alnum:]]", b"[[:blank:]]", b"[[:cntrl:]]", b"[[:graph:]]", b"[[:lower:]]",
          b"[[:print:]]", b"[![:punct:]]", b"[[:xdigit:]]", b"[a\\", b"[a-\\", b"[[:]", b"[A]", b"[A-C]", b"\\a", b"\\*", b"\\/", b"\\!", b"\\#",
          b"[", b"]", b"\\", b" ", b"\\ ", b".", b"-", "é".encode(), b"***", b"x", b"X", b"build", b"[z-a]", b"[--0]", b"\t", b"o", b"!", b"#"]


def pattern(r):
    kind = r.random()
    if kind < 0.35:
        out = r.choice(NAMES)
    elif kind < 0.5:
        out = b"/".join(r.choice(NAMES) for _ in range(r.randint(2, 3)))
    else:
        out = b"".join(r.choice(PIECES) for _ in range(r.randint(1, 6)))
    if r.random() < 0.15:
        out = b"/" + out
    if r.random() < 0.2:
        out += b"/"
    if r.random() < 0.05:
        out += b" " * r.randint(1, 3)
    if r.random() < 0.25:
        out = b"!" + out
    return out


def ignore_file(r):
    lines = [pattern(r) for _ in range(r.randint(1, 8))]
    if r.random() < 0.1:
        lines.insert(r.randint(0, len(lines)), b"")
    if r.random() < 0.1:
        lines.insert(r.randint(0, len(lines)), b"# a note")
    text = (b"\r\n" if r.random() < 0.1 else b"\n").join(lines)
    if r.random() < 0.05:
        text = b"\xef\xbb\xbf" + text
    return text + (b"\n" if r.random() < 0.7 else b"")


def tree(r):
    """Folders and files, without two names that differ only in their case."""
    folders, files, seen = [b""], [], set()
    for _ in range(r.randint(5, 25)):
        base = r.choice(folders)
        path = (base + b"/" if base else b"") + r.choice(NAMES)
        if path.lower() in seen or path.count(b"/") > 4:
            continue
        seen.add(path.lower())
        (folders if r.random() < 0.45 else files).append(path)
    return folders, files


def main():
    count, seed = int(sys.argv[1]), int(sys.argv[2])
    r = random.Random(seed)
    top = os.fsencode(tempfile.mkdtemp())
    env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    subprocess.run(["git", "init", "-q", os.fsdecode(top)], check=True, env=env)
    for _ in range(count):
        for name in os.listdir(top):
            if name != b".git":
                full = os.path.join(top, name)
                shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
        folders, files = tree(r)
        for f in folders[1:]:
            os.mkdir(os.path.join(top, f))
        for f in files:
            open(os.path.join(top, f), "wb").close()
        ignore = {b"": ignore_file(r)}
        for f in folders[1:]:
            if r.random() < 0.3:
                ignore[f] = ignore_file(r)
        for f, text in ignore.items():
            with open(os.path.join(top, f, b".gitignore"), "wb") as out:
                out.write(text)
        any_case = r.random() < 0.3
        paths = folders[1:] + files
        if not paths:
            continue
        got = subprocess.run(
            ["git", "-c", f"core.ignorecase={'true' if any_case else 'false'}", "check-ignore", "--no-index", "-v", "-n", "-z", "--stdin"],
            cwd=top, input=b"\0".join(paths) + b"\0", stdout=subprocess.PIPE, env=env).stdout.split(b"\0")
        answers = []
        for i in range(0, len(got) - 3, 4):
            source, line, text, path = got[i:i + 4]
            answer = ""
            if source:
                answer = ("!" if text.startswith(b"!") else "") + source[:-len(b".gitignore")].rstrip(b"/").decode("latin-1") + ":" + line.decode()
            answers.append([path.decode("latin-1") + ("/" if path in folders else ""), answer])
        assert len(answers) == len(paths)
        print(json.dumps({"any_case": any_case, "ignore": {k.decode("latin-1"): v.decode("latin-1") for k, v in ignore.items()},
                          "paths": answers}, ensure_ascii=False))
    shutil.rmtree(top)


main()
