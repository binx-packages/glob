#!/usr/bin/env python3
"""Makes what the benchmarks read: python3 bench/paths.py FOLDER

FOLDER/paths.txt has the files of a large project, about 60,000 in 6,000 folders,
FOLDER/patterns.txt a hundred patterns, and FOLDER/rules.txt a .gitignore with 40
lines. Always the same ones.
"""
import os
import random
import sys

RULES = """# made by bench/paths.py
*.log
*.tmp
*.o
*.a
*.so
*~
.DS_Store
.env
.env.*
!.env.example
/build
/dist
node_modules/
vendor/
target/
coverage/
.idea/
.vscode/
*.swp
*.class
__pycache__/
*.py[cod]
*.egg-info/
.cache
/public/hot
/public/storage
/storage/*.key
npm-debug.log*
yarn-error.log
**/generated/**
docs/_site
*.min.js
*.map
!important.map
tmp/
[Tt]humbs.db
*.sqlite
*.sqlite-journal
/config/local.*
test-results/
"""
WORDS = "order user invoice city montreal laval quebec route stock pallet price tax report mail queue cache table form login page".split()
ENDS = ["bx"] * 6 + ["md", "json", "html", "css", "js", "txt", "log", "tmp", "o", "map", "png"]


def main():
    to = sys.argv[1]
    r = random.Random(1)
    folders, seen = [""], set()
    while len(folders) < 6000:
        base = r.choice(folders[-1500:])
        name = r.choice(["node_modules", "build", "target", "tmp", "generated"]) if r.random() < 0.02 else f"{r.choice(WORDS)}{r.randint(1, 99)}"
        path = f"{base}{name}/"
        if path.count("/") > 9 or path in seen:
            continue
        seen.add(path)
        folders.append(path)
    names = []
    for path in folders:
        for i in range(r.randint(2, 18)):
            names.append(f"{path}{r.choice(WORDS)}_{r.choice(WORDS)}{i}.{r.choice(ENDS)}")
    kinds = ["*.{e}", "**/{a}_*.{e}", "{a}*/**/{b}*", "**/{a}[0-9]*/*_{b}?.{e}", "**/{{{a},{b}}}_*.{e}"]
    lines = [kinds[i % 5].format(a=r.choice(WORDS), b=r.choice(WORDS), e=r.choice(ENDS)) for i in range(100)]
    os.makedirs(to, exist_ok=True)
    open(os.path.join(to, "rules.txt"), "w").write(RULES)
    open(os.path.join(to, "paths.txt"), "w").write("\n".join(names) + "\n")
    open(os.path.join(to, "patterns.txt"), "w").write("\n".join(lines) + "\n")


main()
