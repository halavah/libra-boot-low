package main

import (
	"os"
	"path/filepath"
	"testing"
)

func TestPresetSelectionKeepsOutputAndClearsPreview(t *testing.T) {
	dir := t.TempDir()
	presets := filepath.Join(dir, "libra-presets")
	if err := os.Mkdir(presets, 0700); err != nil {
		t.Fatal(err)
	}
	file := filepath.Join(presets, "t1001.yml")
	if err := os.WriteFile(file, []byte("fixture"), 0600); err != nil {
		t.Fatal(err)
	}
	d := Desktop{config: "user.yml", out: "chosen-output", digest: "old-preview"}
	for _, badID := range []string{"unknown", "t1000"} {
		if _, err := d.choosePreset(dir, badID); err == nil || d.digest != "old-preview" || d.config != "user.yml" {
			t.Fatalf("failed choice changed state: %q", badID)
		}
	}
	got, err := d.choosePreset(dir, "t1001")
	if err != nil || !got.Confirmed || got.Path != file || d.digest != "" || d.out != "chosen-output" {
		t.Fatalf("selection: %+v, err=%v, output=%q, preview=%q", got, err, d.out, d.digest)
	}
}

func TestPresetCatalogIncludesDefaultAndAllSamples(t *testing.T) {
	items, err := presetCatalog()
	if err != nil || len(items) != 25 || items[0].ID != "t1000" {
		t.Fatalf("catalog: %d entries, err=%v", len(items), err)
	}
	seen := map[string]bool{}
	for _, item := range items {
		if seen[item.ID] || item.Label == "" || item.Group == "" {
			t.Fatalf("invalid catalog item: %+v", item)
		}
		seen[item.ID] = true
	}
}
