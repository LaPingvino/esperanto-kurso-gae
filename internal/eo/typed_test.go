package eo

import "testing"

func TestTypedEqual(t *testing.T) {
	for _, c := range []struct {
		typed, want string
		ok          bool
	}{
		{"ŝipo", "ŝipo", true},
		{"Ŝipo", "ŝipo", true},
		{"sxipo", "ŝipo", true},
		{"SXipo", "ŝipo", true},
		{"shipo", "ŝipo", true},
		{"ankau", "ankaŭ", true},
		{"ankaux", "ankaŭ", true},
		{"cxu", "ĉu", true},
		{"chu", "ĉu", true},
		{"ghojo", "ĝojo", true},
		{"jhurnalo", "ĵurnalo", true},
		{"hhoro", "ĥoro", true},
		{"flughaveno", "flughaveno", true}, // h-system letters in a real word
		{" hundo ", "hundo", true},
		{"sipo", "ŝipo", false},
		{"cipo", "ĉipo", false},
		{"kato", "hundo", false},
		{"", "hundo", false},
		{"", "", true},
	} {
		if got := TypedEqual(c.typed, c.want); got != c.ok {
			t.Errorf("TypedEqual(%q, %q) = %v, want %v", c.typed, c.want, got, c.ok)
		}
	}
}
