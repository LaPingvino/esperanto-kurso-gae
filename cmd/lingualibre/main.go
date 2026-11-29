// Command lingualibre makes the word audio (internal/sonoj) from Lingua
// Libre's Esperanto recordings on Wikimedia Commons (Category:Lingua Libre
// pronunciation-epo): for each word the course teaches at the given levels,
// one recording under a free licence (CC0, CC BY, CC BY-SA; anything else is
// skipped), credited per file (speaker, licence, its Commons page).
//
// It asks Commons' API only, with a descriptive User-Agent, one request at a
// time about a second apart, and keeps what it fetched in -cache (the
// category listing, the files' metadata, the original WAVs), so a second run
// asks nothing again. Each WAV is transcoded to mono MP3 (ffmpeg; Lingua
// Libre already trims the silence) into static/sonoj/vortoj/<pageid>.mp3.
// Rows of other sources (Piper) in vortsonoj.json are kept as they are.
// Run it from the repository's root:
//
//	go run ./cmd/lingualibre                 # A0–A1, everything
//	go run ./cmd/lingualibre -limit 10       # a pilot: the first 10 words
//	go run ./cmd/lingualibre -dry            # the coverage only, no downloads
//	go run ./cmd/lingualibre -refresh        # list the category again
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/revo"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/sonoj"
	"github.com/LaPingvino/esperanto-kurso-gae/seed"
)

const (
	api       = "https://commons.wikimedia.org/w/api.php"
	category  = "Category:Lingua Libre pronunciation-epo"
	userAgent = "esperanto-kurso-builder/1 (+https://esperanto-kurso.net)"
	prefix    = "LL-Q143 (epo)-"
)

var (
	cacheDir = flag.String("cache", filepath.Join(os.Getenv("HOME"), "Projects", ".cache", "lingualibre"), "where to keep what was fetched")
	levels   = flag.String("levels", "A0,A1", "the CEFR levels whose words get audio")
	limit    = flag.Int("limit", 0, "only the first N words that have a recording (a pilot); 0: all")
	dry      = flag.Bool("dry", false, "report the coverage only: no file downloads, nothing written")
	refresh  = flag.Bool("refresh", false, "list the category again instead of using the cached listing")
	jsonOut  = flag.String("json", "internal/sonoj/vortsonoj.json", "the table to write")
	audioDir = flag.String("dir", "static/sonoj", "the folder the table's files are under")
)

// freeLicence is the allowlist: CC0, CC BY and CC BY-SA in any version.
var freeLicence = regexp.MustCompile(`^(CC0( 1\.0)?|CC BY(-SA)? [0-9.]+)$`)

func main() {
	log.SetFlags(0)
	flag.Parse()
	if err := os.MkdirAll(filepath.Join(*cacheDir, "orig"), 0o755); err != nil {
		log.Fatal(err)
	}
	want := map[string]bool{}
	for _, l := range strings.Split(*levels, ",") {
		want[strings.TrimSpace(l)] = true
	}
	cards := taught(want)

	members := listCategory()
	index := map[string][]member{} // spoken word → its recordings
	for _, m := range members {
		for _, c := range parseTitle(m.Title) {
			index[c.word] = append(index[c.word], member{m.PageID, m.Title, c.user})
		}
	}

	// The words to look for: each card's spoken form.
	spoken := map[string]bool{}
	for _, c := range cards {
		if c.spoken != "" {
			spoken[c.spoken] = true
		}
	}
	var cand []member
	for w := range spoken {
		cand = append(cand, index[w]...)
	}
	meta := metadata(cand)

	// Free recordings per word; a speaker's reach decides between them.
	byWord := map[string][]*fileMeta{}
	reach := map[string]int{}
	skipped := map[string]int{}
	for w := range spoken {
		users := map[string]bool{}
		for _, m := range index[w] {
			fm := meta[m.PageID]
			if fm == nil || fm.URL == "" {
				skipped["no metadata"]++
				continue
			}
			if !freeLicence.MatchString(fm.License) {
				skipped["licence "+fm.License]++
				continue
			}
			fm.speaker = m.user
			byWord[w] = append(byWord[w], fm)
			users[m.user] = true
		}
		for u := range users {
			reach[u]++
		}
	}
	pick := map[string]*fileMeta{}
	var words []string
	for w, fms := range byWord {
		sort.Slice(fms, func(i, j int) bool {
			a, b := fms[i], fms[j]
			if reach[a.speaker] != reach[b.speaker] {
				return reach[a.speaker] > reach[b.speaker]
			}
			if a.speaker != b.speaker {
				return a.speaker < b.speaker
			}
			return a.PageID < b.PageID
		})
		pick[w] = fms[0]
		words = append(words, w)
	}
	sort.Strings(words)
	if *limit > 0 && len(words) > *limit {
		words = words[:*limit]
	}
	report(cards, pick, skipped)
	if *dry {
		return
	}

	// Root cards each clip serves.
	rootsOf := map[string][]string{}
	for _, c := range cards {
		if c.root && c.spoken != "" && pick[c.spoken] != nil {
			rootsOf[c.spoken] = appendOnce(rootsOf[c.spoken], c.word)
		}
	}
	var rows []*sonoj.Clip
	for _, r := range readTable() {
		if r.Source != sonoj.LinguaLibre {
			rows = append(rows, r) // other sources are not this command's
		}
	}
	outDir := filepath.Join(*audioDir, "vortoj")
	if err := os.MkdirAll(outDir, 0o755); err != nil {
		log.Fatal(err)
	}
	keep := map[string]bool{}
	for _, w := range words {
		fm := pick[w]
		file := fmt.Sprintf("vortoj/%d.mp3", fm.PageID)
		dst := filepath.Join(*audioDir, file)
		keep[filepath.Base(dst)] = true
		secs, err := makeMP3(fm, dst)
		if err != nil {
			log.Printf("%s (%s): %v; skipped", w, fm.Title, err)
			continue
		}
		roots := rootsOf[w]
		sort.Strings(roots)
		rows = append(rows, &sonoj.Clip{
			Word: w, Roots: roots, File: file, Source: sonoj.LinguaLibre,
			Title: fm.Title, Page: fm.Page, Speaker: fm.speaker, Author: fm.Artist,
			License: fm.License, LicenseURL: fm.LicenseURL, Seconds: secs,
		})
	}
	// Files no row names any more (a word dropped, another speaker chosen).
	if *limit == 0 {
		ents, _ := os.ReadDir(outDir)
		for _, e := range ents {
			if strings.HasSuffix(e.Name(), ".mp3") && !keep[e.Name()] && !named(rows, "vortoj/"+e.Name()) {
				os.Remove(filepath.Join(outDir, e.Name()))
			}
		}
	}
	sort.SliceStable(rows, func(i, j int) bool {
		if rows[i].Word != rows[j].Word {
			return rows[i].Word < rows[j].Word
		}
		return rows[i].Source < rows[j].Source
	})
	writeTable(rows)
	log.Printf("wrote %s: %d rows", *jsonOut, len(rows))
}

func named(rows []*sonoj.Clip, file string) bool {
	for _, r := range rows {
		if r.File == file {
			return true
		}
	}
	return false
}

func appendOnce(s []string, v string) []string {
	for _, x := range s {
		if x == v {
			return s
		}
	}
	return append(s, v)
}

// ---- the course's words ----

type card struct {
	word   string // as the card has it (akv, akvo, kiu)
	root   bool   // a root card (tag radiko)
	spoken string // the word to hear: the word itself, or a root's main word (akvo); "" when none
	level  string
}

type rawItem struct {
	Slug    string
	Type    string
	Content map[string]any
	Tags    []string
	Rating  float64
	Level   string
	Status  string
}

func cefr(r float64) string {
	switch {
	case r < 1000:
		return "A0"
	case r < 1200:
		return "A1"
	case r < 1400:
		return "A2"
	case r < 1600:
		return "B1"
	case r < 1800:
		return "B2"
	case r < 2000:
		return "C1"
	}
	return "C2"
}

// taught lists the vocab cards of the seed and of content/builder at the
// wanted levels, one per word (affixes left out: they are not spoken alone).
func taught(want map[string]bool) []card {
	var items []rawItem
	read := func(name string, b []byte) {
		var batch []rawItem
		if err := json.Unmarshal(b, &batch); err != nil {
			log.Printf("%s: %v (skipped)", name, err)
			return
		}
		items = append(items, batch...)
	}
	fs.WalkDir(seed.FS, ".", func(p string, d fs.DirEntry, err error) error {
		if err == nil && !d.IsDir() && strings.HasSuffix(p, ".json") {
			b, _ := seed.FS.ReadFile(p)
			read(p, b)
		}
		return nil
	})
	builder, _ := filepath.Glob("content/builder/*.json")
	for _, p := range builder {
		b, _ := os.ReadFile(p)
		read(p, b)
	}
	seen := map[string]bool{}
	var out []card
	for _, it := range items {
		if it.Type != "vocab" || it.Status == "retired" {
			continue
		}
		lvl := it.Level
		if lvl == "" {
			lvl = cefr(it.Rating)
		}
		if !want[lvl] {
			continue
		}
		w, _ := it.Content["word"].(string)
		w = strings.ToLower(strings.TrimSpace(w))
		c := card{word: w, level: lvl}
		affix := false
		for _, t := range it.Tags {
			switch t {
			case "radiko":
				c.root = true
			case "sufikso", "prefikso":
				affix = true
			}
		}
		if w == "" || affix || strings.Contains(w, "-") {
			continue
		}
		key := w
		if c.root {
			key = "√" + w
		}
		if seen[key] {
			continue
		}
		seen[key] = true
		c.spoken = w
		if c.root {
			c.spoken = ""
			if h := revo.Lookup(w, true); h != nil && h.Root && len(h.Heads) > 0 {
				c.spoken = revo.Normalize(h.Heads[0])
			}
		}
		out = append(out, c)
	}
	return out
}

func report(cards []card, pick map[string]*fileMeta, skipped map[string]int) {
	var full, fullHit, roots, rootHit, noForm int
	var missing []string
	for _, c := range cards {
		hit := c.spoken != "" && pick[c.spoken] != nil
		if c.root {
			roots++
			if c.spoken == "" {
				noForm++
			}
			if hit {
				rootHit++
			}
		} else {
			full++
			if hit {
				fullHit++
			}
		}
		if !hit && !c.root {
			missing = append(missing, c.word)
		}
	}
	sort.Strings(missing)
	licences := map[string]int{}
	speakers := map[string]int{}
	for _, fm := range pick {
		licences[fm.License]++
		speakers[fm.speaker]++
	}
	log.Printf("words taught (%s): %d full words, %d with a recording; %d root cards, %d with a recording (%d with no main word in ReVo)",
		*levels, full, fullHit, roots, rootHit, noForm)
	log.Printf("licences picked: %v", licences)
	log.Printf("speakers picked: %v", speakers)
	if len(skipped) > 0 {
		log.Printf("recordings skipped: %v", skipped)
	}
	if len(missing) > 0 {
		os.WriteFile(filepath.Join(*cacheDir, "missing.txt"), []byte(strings.Join(missing, "\n")+"\n"), 0o644)
		log.Printf("full words with no free recording: %d (listed in %s)", len(missing), filepath.Join(*cacheDir, "missing.txt"))
	}
}

// ---- Commons ----

type member struct {
	PageID int    `json:"pageid"`
	Title  string `json:"title"`
	user   string
}

type split struct{ user, word string }

// parseTitle reads "File:LL-Q143 (epo)-Speaker-word.wav" into its possible
// (speaker, word) pairs: a speaker's name may hold a hyphen, so every
// split is offered and only the course's words are ever looked up. A word
// with a leading hyphen ("--a": the ending -a) leaves the speaker ending in
// a hyphen, which no split accepts.
func parseTitle(title string) []split {
	t := strings.TrimPrefix(title, "File:")
	rest, ok := strings.CutPrefix(t, prefix)
	if !ok {
		return nil
	}
	ext := filepath.Ext(rest)
	if !strings.EqualFold(ext, ".wav") {
		return nil
	}
	rest = strings.TrimSuffix(rest, ext)
	var out []split
	for i := 1; i < len(rest)-1; i++ {
		if rest[i] != '-' || rest[i-1] == '-' {
			continue
		}
		w := strings.ToLower(strings.TrimSpace(rest[i+1:]))
		if w == "" || strings.HasPrefix(w, "-") {
			continue
		}
		out = append(out, split{rest[:i], w})
	}
	return out
}

var client = &http.Client{Timeout: 60 * time.Second}
var last time.Time

// get asks Commons, at most one request a second, honouring 429 and
// Retry-After.
func get(u string) ([]byte, error) {
	for attempt := 0; attempt < 5; attempt++ {
		if d := time.Second - time.Since(last); d > 0 {
			time.Sleep(d)
		}
		last = time.Now()
		req, _ := http.NewRequest("GET", u, nil)
		req.Header.Set("User-Agent", userAgent)
		res, err := client.Do(req)
		if err != nil {
			return nil, err
		}
		b, err := io.ReadAll(res.Body)
		res.Body.Close()
		if res.StatusCode == 429 || res.StatusCode == 503 {
			wait := 30 * time.Second
			if s, err := strconv.Atoi(res.Header.Get("Retry-After")); err == nil {
				wait = time.Duration(s) * time.Second
			}
			log.Printf("%d from %s; waiting %s", res.StatusCode, res.Request.URL.Host, wait)
			time.Sleep(wait)
			continue
		}
		if res.StatusCode != 200 {
			return nil, fmt.Errorf("%s: %s", u, res.Status)
		}
		return b, err
	}
	return nil, fmt.Errorf("%s: gave up after repeated 429/503", u)
}

func listCategory() []member {
	path := filepath.Join(*cacheDir, "category.json")
	if b, err := os.ReadFile(path); err == nil && !*refresh {
		var ms []member
		if json.Unmarshal(b, &ms) == nil {
			return ms
		}
	}
	var ms []member
	cont := ""
	for {
		q := url.Values{"action": {"query"}, "list": {"categorymembers"}, "cmtitle": {category},
			"cmtype": {"file"}, "cmlimit": {"500"}, "format": {"json"}, "formatversion": {"2"}}
		if cont != "" {
			q.Set("cmcontinue", cont)
		}
		b, err := get(api + "?" + q.Encode())
		if err != nil {
			log.Fatal(err)
		}
		var r struct {
			Continue struct {
				Cm string `json:"cmcontinue"`
			} `json:"continue"`
			Query struct {
				Members []member `json:"categorymembers"`
			} `json:"query"`
		}
		if err := json.Unmarshal(b, &r); err != nil {
			log.Fatal(err)
		}
		ms = append(ms, r.Query.Members...)
		log.Printf("category: %d files", len(ms))
		if r.Continue.Cm == "" {
			break
		}
		cont = r.Continue.Cm
	}
	b, _ := json.Marshal(ms)
	if err := os.WriteFile(path, b, 0o644); err != nil {
		log.Fatal(err)
	}
	return ms
}

type fileMeta struct {
	PageID     int    `json:"pageid"`
	Title      string `json:"title"`
	URL        string `json:"url"`
	Page       string `json:"page"`
	Mime       string `json:"mime"`
	Size       int    `json:"size"`
	License    string `json:"license"`
	LicenseURL string `json:"license_url"`
	Artist     string `json:"artist"`
	speaker    string
}

var tags = regexp.MustCompile(`<[^>]*>`)

func plain(html string) string {
	s := tags.ReplaceAllString(html, "")
	s = strings.NewReplacer("&amp;", "&", "&lt;", "<", "&gt;", ">", "&quot;", `"`, "&#039;", "'", "&#39;", "'").Replace(s)
	return strings.Join(strings.Fields(s), " ")
}

// metadata returns each file's licence, author and URLs (imageinfo with
// extmetadata, 50 titles a request), cached in meta.json by page id.
func metadata(ms []member) map[int]*fileMeta {
	path := filepath.Join(*cacheDir, "meta.json")
	have := map[int]*fileMeta{}
	if b, err := os.ReadFile(path); err == nil {
		json.Unmarshal(b, &have)
	}
	var todo []member
	for _, m := range ms {
		if have[m.PageID] == nil {
			todo = append(todo, m)
		}
	}
	sort.Slice(todo, func(i, j int) bool { return todo[i].PageID < todo[j].PageID })
	for i := 0; i < len(todo); i += 50 {
		j := min(i+50, len(todo))
		var ids []string
		for _, m := range todo[i:j] {
			ids = append(ids, strconv.Itoa(m.PageID))
		}
		q := url.Values{"action": {"query"}, "prop": {"imageinfo"}, "pageids": {strings.Join(ids, "|")},
			"iiprop": {"url|size|mime|extmetadata"}, "iiextmetadatafilter": {"LicenseShortName|LicenseUrl|Artist"},
			"format": {"json"}, "formatversion": {"2"}}
		b, err := get(api + "?" + q.Encode())
		if err != nil {
			log.Fatal(err)
		}
		var r struct {
			Query struct {
				Pages []struct {
					PageID    int    `json:"pageid"`
					Title     string `json:"title"`
					ImageInfo []struct {
						URL     string `json:"url"`
						DescURL string `json:"descriptionurl"`
						Mime    string `json:"mime"`
						Size    int    `json:"size"`
						Ext     map[string]struct {
							Value string `json:"value"`
						} `json:"extmetadata"`
					} `json:"imageinfo"`
				} `json:"pages"`
			} `json:"query"`
		}
		if err := json.Unmarshal(b, &r); err != nil {
			log.Fatal(err)
		}
		for _, p := range r.Query.Pages {
			fm := &fileMeta{PageID: p.PageID, Title: p.Title}
			if len(p.ImageInfo) > 0 {
				ii := p.ImageInfo[0]
				fm.URL, fm.Page, fm.Mime, fm.Size = ii.URL, ii.DescURL, ii.Mime, ii.Size
				fm.License = plain(ii.Ext["LicenseShortName"].Value)
				fm.LicenseURL = plain(ii.Ext["LicenseUrl"].Value)
				fm.Artist = plain(ii.Ext["Artist"].Value)
			}
			have[p.PageID] = fm
		}
		log.Printf("metadata: %d/%d", j, len(todo))
		b, _ = json.Marshal(have)
		os.WriteFile(path, b, 0o644)
	}
	return have
}

// makeMP3 downloads the original (once, into the cache) and writes dst:
// mono MP3, 40 kbit/s. It returns its length.
func makeMP3(fm *fileMeta, dst string) (float64, error) {
	orig := filepath.Join(*cacheDir, "orig", fmt.Sprintf("%d.wav", fm.PageID))
	if _, err := os.Stat(orig); err != nil {
		b, err := get(fm.URL)
		if err != nil {
			return 0, err
		}
		if err := os.WriteFile(orig+".part", b, 0o644); err != nil {
			return 0, err
		}
		if err := os.Rename(orig+".part", orig); err != nil {
			return 0, err
		}
	}
	if _, err := os.Stat(dst); err != nil {
		cmd := exec.Command("ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", orig,
			"-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "40k", "-map_metadata", "-1", dst)
		if out, err := cmd.CombinedOutput(); err != nil {
			os.Remove(dst)
			return 0, fmt.Errorf("ffmpeg: %v: %s", err, out)
		}
	}
	out, err := exec.Command("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst).Output()
	if err != nil {
		return 0, err
	}
	secs, _ := strconv.ParseFloat(strings.TrimSpace(string(out)), 64)
	if secs < 0.15 {
		os.Remove(dst)
		return 0, fmt.Errorf("only %.2fs long", secs)
	}
	return float64(int(secs*100+0.5)) / 100, nil
}

func readTable() []*sonoj.Clip {
	var rows []*sonoj.Clip
	if b, err := os.ReadFile(*jsonOut); err == nil {
		json.Unmarshal(b, &rows)
	}
	return rows
}

// writeTable writes one row per line, like vortbildoj.json.
func writeTable(rows []*sonoj.Clip) {
	var sb strings.Builder
	sb.WriteString("[\n")
	for i, r := range rows {
		var b strings.Builder
		enc := json.NewEncoder(&b)
		enc.SetEscapeHTML(false)
		if err := enc.Encode(r); err != nil {
			log.Fatal(err)
		}
		sb.WriteString(strings.TrimSuffix(b.String(), "\n"))
		if i < len(rows)-1 {
			sb.WriteString(",")
		}
		sb.WriteString("\n")
	}
	sb.WriteString("]\n")
	if err := os.WriteFile(*jsonOut, []byte(sb.String()), 0o644); err != nil {
		log.Fatal(err)
	}
}
