// Package seed provides access to embedded seed JSON files.
package seed

import "embed"

// FS holds the seed files (seed/*.json): what the admin seed page loads,
// and what internal/seedsync brings live items up to.
//
//go:embed *.json
var FS embed.FS

// Was holds the seed's earlier versions (seed/was/*.json, written by
// cmd/seed-was): what an unedited live seed item can be (internal/seedsync).
//
//go:embed was/*.json
var Was embed.FS
