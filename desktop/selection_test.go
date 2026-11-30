package main

import "testing"

func TestSelectionPreservesPreviewOnCancelAndInvalidatesOnReselect(t *testing.T) {
	d := Desktop{config: "/demo.yml", digest: "accepted-plan"}
	cancel := d.applySelection(&d.config, nil)
	if cancel.Confirmed || cancel.Path != "/demo.yml" || d.digest != "accepted-plan" {
		t.Fatalf("cancel changed selection or preview: %+v (%q)", cancel, d.digest)
	}
	reselect := d.applySelection(&d.config, []string{"/demo.yml"})
	if !reselect.Confirmed || reselect.Path != "/demo.yml" || d.digest != "" {
		t.Fatalf("confirmed reselection did not clear preview: %+v (%q)", reselect, d.digest)
	}
}
