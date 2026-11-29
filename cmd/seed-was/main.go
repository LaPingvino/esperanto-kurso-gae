// Command seed-was writes the seed's earlier versions for internal/seedsync:
// every seed item whose type or content at a git revision differs from the
// working tree's seed (or which the working tree no longer has: retired).
//
//	go run ./cmd/seed-was [-C repo] REV > seed/was/YYYYMMDD-REV.json
//
// REV is the revision before the seed change (e.g. abc123^). Commit the file
// with the change; after the deploy, scripts/builder.sh seed shows the plan
// (docs/BUILDER.md, "Seed changes"). Items of another author than the seed's
// are left out: the sync touches only seed items.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"sort"
	"strings"
	"testing/fstest"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/seedsync"
)

func git(repo string, args ...string) []byte {
	out, err := exec.Command("git", append([]string{"-C", repo}, args...)...).Output()
	if err != nil {
		log.Fatalf("git %s: %v", strings.Join(args, " "), err)
	}
	return out
}

func main() {
	repo := flag.String("C", ".", "the repository")
	flag.Parse()
	if flag.NArg() != 1 {
		log.Fatal("usage: seed-was [-C repo] REV")
	}
	rev := flag.Arg(0)
	old := fstest.MapFS{}
	for _, n := range strings.Fields(string(git(*repo, "ls-tree", "--name-only", rev, "seed/"))) {
		if path.Ext(n) == ".json" && path.Dir(n) == "seed" {
			old[path.Base(n)] = &fstest.MapFile{Data: git(*repo, "show", rev+":"+n)}
		}
	}
	was, _, err := seedsync.LoadSeed(old)
	if err != nil {
		log.Fatal(err)
	}
	cur, _, err := seedsync.LoadSeed(os.DirFS(filepath.Join(*repo, "seed")))
	if err != nil {
		log.Fatal(err)
	}
	short := strings.TrimSpace(string(git(*repo, "rev-parse", "--short", rev)))
	var out []seedsync.Prior
	for slug, w := range was {
		if w.AuthorID != "" && w.AuthorID != seedsync.SeedOrigin {
			continue
		}
		if c := cur[slug]; c != nil && c.Type == w.Type && seedsync.SameContent(c.Content, w.Content) {
			continue
		}
		out = append(out, seedsync.Prior{Slug: slug, Rev: short, Type: w.Type, Content: w.Content, Status: w.Status})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Slug < out[j].Slug })
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", " ")
	enc.SetEscapeHTML(false)
	if err := enc.Encode(out); err != nil {
		log.Fatal(err)
	}
	fmt.Fprintf(os.Stderr, "%d earlier versions at %s\n", len(out), short)
}
