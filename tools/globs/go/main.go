// Random patterns and paths, and what doublestar says about each:
//
//	go run . 2500 3 | (cd ../rust && cargo run --release --quiet) > ../../../tests/data/globs.txt
//
// One line for each: the pattern, the path, 1 or 0, with tabs between them.
package main

import (
	"bufio"
	"fmt"
	"math/rand"
	"os"
	"strconv"
	"strings"

	"github.com/bmatcuk/doublestar/v4"
)

var pieces = []string{"a", "b", "c", "ab", ".", "-", "é", "A", "1", "*", "*", "*", "?", "[ab]", "[!a]", "[a-c]", "[^b-z]", "[é-ü]", "\\*", "\\[", "{a,b}", "{ab,c*}", "{,b}", "{a,{b,c}}", "{a?,[bc]}"}
var letters = []string{"a", "b", "c", "ab", ".", "-", "é", "A", "1", "*", "[", "ç"}

func name(r *rand.Rand, from []string, most int) string {
	var s strings.Builder
	for range 1 + r.Intn(most) {
		s.WriteString(from[r.Intn(len(from))])
	}
	return s.String()
}

// A path that has a fair chance: made from the pattern itself.
func like(r *rand.Rand, pattern string) string {
	var s strings.Builder
	depth, skip := 0, false
	for i := 0; i < len(pattern); {
		c := pattern[i]
		switch {
		case c == '\\':
			i++
			s.WriteByte(pattern[i])
			i++
			continue
		case strings.HasPrefix(pattern[i:], "**/"):
			for range r.Intn(3) {
				s.WriteString(name(r, letters, 2) + "/")
			}
			i += 3
			continue
		case strings.HasPrefix(pattern[i:], "**"):
			s.WriteString(name(r, letters, 2))
			for range r.Intn(3) {
				s.WriteString("/" + name(r, letters, 2))
			}
			i += 2
			continue
		case c == '*':
			if r.Intn(3) > 0 {
				s.WriteString(name(r, letters, 2))
			}
		case c == '?':
			s.WriteString(letters[r.Intn(len(letters))])
		case c == '[':
			i += strings.IndexByte(pattern[i:], ']')
			s.WriteString([]string{"a", "b", "c", "ê", "z"}[r.Intn(5)])
		case c == '{':
			depth++
			skip = r.Intn(2) == 0
		case c == '}':
			depth--
			skip = false
		case c == ',' && depth > 0:
			skip = !skip
		default:
			if !skip {
				s.WriteByte(c)
			}
		}
		i++
	}
	return s.String()
}

func main() {
	count, _ := strconv.Atoi(os.Args[1])
	seed, _ := strconv.ParseInt(os.Args[2], 10, 64)
	r := rand.New(rand.NewSource(seed))
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for range count {
		var parts []string
		for range 1 + r.Intn(4) {
			if r.Intn(5) == 0 {
				parts = append(parts, "**")
			} else {
				parts = append(parts, name(r, pieces, 4))
			}
		}
		pattern := strings.Join(parts, "/")
		for range 8 {
			path := like(r, pattern)
			if r.Intn(4) == 0 {
				path = name(r, letters, 3) + "/" + name(r, letters, 3)
			}
			if !strings.HasPrefix(path, "/") && !strings.HasSuffix(path, "/") && !strings.Contains(path, "//") && path != "" {
				yes, err := doublestar.Match(pattern, path)
				if err != nil {
					panic(pattern)
				}
				n := 0
				if yes {
					n = 1
				}
				fmt.Fprintf(out, "%s\t%s\t%d\n", pattern, path, n)
			}
		}
	}
}
