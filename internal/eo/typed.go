package eo

import "strings"

// The typing systems: an answer typed without the accented letters. The
// x-system (cx → ĉ … ux → ŭ) is what the site's answer field converts as you
// type (static/eo.js); the h-system (ch → ĉ … sh → ŝ, its ŭ a plain u) is the
// older one. The h-system's letters also occur in real words (flughaveno,
// dishaki), so a typed answer is not converted from it: both sides are
// folded to the h-system instead (as the game does: game/scripts/hfold.gml,
// xsys.gml), and "flughaveno" stays flughaveno while "sxipo", "ŝipo" and
// "shipo" are one word.

var xSystem = strings.NewReplacer(
	"cx", "ĉ", "gx", "ĝ", "hx", "ĥ", "jx", "ĵ", "sx", "ŝ", "ux", "ŭ",
)

var hFold = strings.NewReplacer(
	"ĉ", "ch", "ĝ", "gh", "ĥ", "hh", "ĵ", "jh", "ŝ", "sh", "ŭ", "u",
)

// TypedFold is s as the h-system writes it, in small letters, after the
// x-system: two spellings of one answer fold alike.
func TypedFold(s string) string {
	return hFold.Replace(xSystem.Replace(strings.ToLower(strings.TrimSpace(s))))
}

// TypedEqual reports whether a typed answer is the expected one, in any
// case and in the x- or h-system.
func TypedEqual(typed, want string) bool {
	typed, want = strings.TrimSpace(typed), strings.TrimSpace(want)
	if strings.EqualFold(typed, want) {
		return true
	}
	return want != "" && TypedFold(typed) == TypedFold(want)
}
