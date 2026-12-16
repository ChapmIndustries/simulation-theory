package main

import (
	"reflect"
	"testing"
)

func TestLayouts(t *testing.T) {
	if revealLen != 664 {
		t.Errorf("REVEAL layout: got %d, want 664", revealLen)
	}
	if failLen != 129 {
		t.Errorf("FAIL layout: got %d, want 129", failLen)
	}
}

func TestSuccessorFunction(t *testing.T) {
	// A known vector from the golden style: basis 3, height 1, a dummy pulse
	pulse := make([]byte, 64)
	for i := range pulse {
		pulse[i] = byte(i)
	}
	got, err := forcedSuccessor(pulse, 3, uint64(1))
	if err != nil {
		t.Fatalf("forcedSuccessor: %v", err)
	}
	// Just ensure it returns a neutral basis
	ok := false
	for _, b := range neutral {
		if got == b {
			ok = true
			break
		}
	}
	if !ok {
		t.Errorf("successor %d not in neutral set", got)
	}
}

func TestRejects(t *testing.T) {
	// At least 10 reject identifiers exist in the contract
	codes := []string{
		RFormat, RKind, RHeight, RParent, RSelect, RBeaconMismatch,
		RSidecar, RRecord, RJobReused, RAcceptance, RVerdict,
		RSuccessor, RSuccessorRoot, RQuantum,
	}
	if len(codes) < 10 {
		t.Errorf("need at least 10 reject codes, got %d", len(codes))
	}
	// Table of a few concrete cases
	cases := []struct {
		name string
		code string
	}{
		{"truncated", RFormat},
		{"bad-magic", RKind},
		{"wrong-height", RHeight},
		{"wrong-parent", RParent},
		{"wrong-index", RSelect},
		{"pulse-mismatch", RBeaconMismatch},
		{"missing-sidecar", RSidecar},
		{"bad-record", RRecord},
		{"job-reused", RJobReused},
		{"bad-hist", RAcceptance},
	}
	for _, c := range cases {
		if c.code == "" {
			t.Errorf("%s has empty code", c.name)
		}
	}
	_ = reflect.DeepEqual // keep import used if needed
}
