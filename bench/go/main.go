// The same work as speed.bx, with what Go programs use for it.
package main

import (
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/bmatcuk/doublestar/v4"
	ignore "github.com/sabhiram/go-gitignore"
)

func timed(what string, times, things int, work func() int) {
	best, count := time.Hour, 0
	for range times {
		start := time.Now()
		count = work()
		best = min(best, time.Since(start))
	}
	fmt.Printf("%s|Go|%f|%d\n", what, float64(best.Nanoseconds())/float64(things), count)
}

func each(what string, paths []string, ask func(string) bool) {
	timed(what+" (ns a path)", 5, len(paths), func() int {
		count := 0
		for _, path := range paths {
			if ask(path) {
				count++
			}
		}
		return count
	})
}

func read(path string) string {
	text, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	return string(text)
}

func lines(path string) []string {
	return strings.Split(strings.TrimSpace(read(path)), "\n")
}

func main() {
	folder := os.Args[1]
	paths, texts := lines(folder+"/paths.txt"), lines(folder+"/patterns.txt")

	each("one pattern", paths, func(p string) bool {
		return doublestar.MatchUnvalidated("**/order*/*_{tax,mail}[0-9].bx", p)
	})
	each("`**/*.bx`", paths, func(p string) bool {
		return doublestar.MatchUnvalidated("**/*.bx", p)
	})
	each("100 patterns, does one match", paths, func(p string) bool {
		for _, one := range texts {
			if doublestar.MatchUnvalidated(one, p) {
				return true
			}
		}
		return false
	})
	timed("100 patterns, which match (ns a path)", 5, len(paths), func() int {
		count := 0
		for _, p := range paths {
			for _, one := range texts {
				if doublestar.MatchUnvalidated(one, p) {
					count++
				}
			}
		}
		return count
	})
	rules := read(folder + "/rules.txt")
	compiled := ignore.CompileIgnoreLines(strings.Split(rules, "\n")...)
	each("a .gitignore of 38 rules", paths, compiled.MatchesPath)

	timed("reading the .gitignore (µs)", 10, 1000, func() int {
		ignore.CompileIgnoreLines(strings.Split(rules, "\n")...)
		return 0
	})
}
