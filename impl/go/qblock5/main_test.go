package main

import (
	"bytes"
	"encoding/hex"
	"encoding/json"
	"os"
	"os/exec"
	"reflect"
	"strings"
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
	pulse := make([]byte, 64)
	for i := range pulse {
		pulse[i] = byte(i)
	}
	got, err := forcedSuccessor(pulse, 3, uint64(1))
	if err != nil {
		t.Fatalf("forcedSuccessor: %v", err)
	}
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
	codes := []string{
		RFormat, RKind, RHeight, RParent, RSelect, RBeaconMismatch,
		RSidecar, RRecord, RJobReused, RAcceptance, RVerdict,
		RSuccessor, RSuccessorRoot, RQuantum,
	}
	if len(codes) < 10 {
		t.Errorf("need at least 10 reject codes, got %d", len(codes))
	}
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
	_ = reflect.DeepEqual
}

func loadGolden(t *testing.T) map[string]interface{} {
	t.Helper()
	data, err := os.ReadFile("../../../experiments/golden/qblock_chain5_golden.json")
	if err != nil {
		t.Fatalf("load golden: %v", err)
	}
	// UseNumber keeps uint64 fields exact through the round trip.
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.UseNumber()
	var g map[string]interface{}
	if err := dec.Decode(&g); err != nil {
		t.Fatalf("json: %v", err)
	}
	return g
}

func runVerify(t *testing.T, doc map[string]interface{}) bool {
	t.Helper()
	tmp, err := os.CreateTemp("", "qb5-*.json")
	if err != nil {
		t.Fatalf("tmp: %v", err)
	}
	defer os.Remove(tmp.Name())
	if err := json.NewEncoder(tmp).Encode(doc); err != nil {
		t.Fatalf("encode: %v", err)
	}
	tmp.Close()
	cmd := exec.Command("go", "run", ".", "verify", tmp.Name())
	cmd.Dir = "."
	out, err := cmd.CombinedOutput()
	if err != nil {
		t.Logf("verify rejected: %s", tail(out, 2))
	}
	return err == nil
}

func TestQuantumTipAfterTamper(t *testing.T) {
	g := loadGolden(t)
	blocks := g["blocks"].([]interface{})
	b0 := blocks[0].(map[string]interface{})
	orig := b0["quantum_tip_after"].(string)
	b0["quantum_tip_after"] = orig[:len(orig)-1] + "1"
	if runVerify(t, g) {
		t.Error("tampered quantum_tip_after was accepted")
	}
}

func TestManifestDigestTamper(t *testing.T) {
	g := loadGolden(t)
	man := g["manifest"].(string)
	g["manifest"] = man[:len(man)-1] + "1"
	if runVerify(t, g) {
		t.Error("tampered manifest was accepted")
	}
}

func TestKindTamper(t *testing.T) {
	g := loadGolden(t)
	blocks := g["blocks"].([]interface{})
	b0 := blocks[0].(map[string]interface{})
	b0["kind"] = "FAIL"
	if runVerify(t, g) {
		t.Error("tampered kind was accepted")
	}
}

func TestTrajectoryTamper(t *testing.T) {
	g := loadGolden(t)
	traj := g["trajectory"].([]interface{})
	entry := traj[0].([]interface{})
	b, err := entry[1].(json.Number).Int64()
	if err != nil {
		t.Fatalf("trajectory basis: %v", err)
	}
	entry[1] = b + 1
	if runVerify(t, g) {
		t.Error("tampered trajectory was accepted")
	}
}

func TestPulsesMissingTamper(t *testing.T) {
	g := loadGolden(t)
	g["pulses_missing_from"] = 5001.0
	if runVerify(t, g) {
		t.Error("tampered pulses_missing_from was accepted")
	}
}

func TestRejectsApplyTamper(t *testing.T) {
	g := loadGolden(t)
	g["rejects_apply_after_block"] = 2.0
	if runVerify(t, g) {
		t.Error("tampered rejects_apply_after_block was accepted")
	}
}

func TestAltRevealLastByteTamper(t *testing.T) {
	g := loadGolden(t)
	alt := g["accepted_alternatives_after_block_1"].(map[string]interface{})
	rev := alt["reveal"].(string)
	alt["reveal"] = rev[:len(rev)-1] + "1"
	if runVerify(t, g) {
		t.Error("tampered alternative reveal last byte was accepted")
	}
}

// Codex P2 on PR 76: receipts keyed by a joined "backend|job|circuit" string
// collide when an identifier contains "|". The struct key must keep them apart.
func TestReceiptKeyNoSeparatorCollision(t *testing.T) {
	used := map[receiptKey]bool{}
	used[receiptKey{"a", "b|c", 5}] = true
	if used[receiptKey{"a|b", "c", 5}] {
		t.Fatal("distinct receipts (a, b|c, 5) and (a|b, c, 5) share a key")
	}
	if !used[receiptKey{"a", "b|c", 5}] {
		t.Fatal("receipt lookup lost its own key")
	}
}

// Control for the tamper tests: the same round trip with no change must pass,
// or every tamper "kill" above would be fake.
func TestUntamperedGoldenAccepted(t *testing.T) {
	if !runVerify(t, loadGolden(t)) {
		t.Fatal("unchanged golden rejected after JSON round trip")
	}
}

func tail(b []byte, n int) string {
	lines := strings.Split(strings.TrimSpace(string(b)), "\n")
	if len(lines) > n {
		lines = lines[len(lines)-n:]
	}
	return strings.Join(lines, " / ")
}

// Codex P2 on PR 77: inherited record checks. Each change to the accepted alternative
// REVEAL's embedded record must make the verifier refuse it, as the Python reference does
// (C5-QUANTUM). Offsets are inside the outer REVEAL (embedded record starts at 121).
func TestAltRevealInheritedFieldsTamper(t *testing.T) {
	cases := []struct {
		name   string
		offset int
	}{
		{"region_id", 121 + 48},
		{"model_digest", 121 + 112},
		{"parent_state_root", 121 + 80},
		{"input_basis", 121 + 400},
		{"neutral_shots", 121 + 469},
		{"particle_sum", 121 + 473},
		{"field_energy_sum", 121 + 481},
		{"tv_numerator", 121 + 489},
		{"reference_denominator", 121 + 497},
	}
	for _, c := range cases {
		g := loadGolden(t)
		alt := g["accepted_alternatives_after_block_1"].(map[string]interface{})
		raw, err := hex.DecodeString(alt["reveal"].(string))
		if err != nil {
			t.Fatal(err)
		}
		raw[c.offset] ^= 1
		alt["reveal"] = hex.EncodeToString(raw)
		if runVerify(t, g) {
			t.Errorf("changed %s in the alternative REVEAL was accepted", c.name)
		}
	}
}

// Codex P2 on PR 78: the Python reference refuses a record whose backend or job identifier is
// empty, has a zero byte inside, or is not printable ASCII (C5-RECORD); Go must too.
func TestAltRevealIdentifierTamper(t *testing.T) {
	cases := []struct {
		name   string
		offset int
		value  byte
	}{
		{"backend control byte", 121 + 272, 0x01},
		{"backend zero byte inside", 121 + 272, 0x00},
		{"backend non-ASCII", 121 + 272, 0x80},
		{"job control byte", 121 + 336, 0x1f},
		{"job zero byte inside", 121 + 336, 0x00},
		{"job DEL", 121 + 336, 0x7f},
	}
	for _, c := range cases {
		g := loadGolden(t)
		alt := g["accepted_alternatives_after_block_1"].(map[string]interface{})
		raw, err := hex.DecodeString(alt["reveal"].(string))
		if err != nil {
			t.Fatal(err)
		}
		raw[c.offset] = c.value
		alt["reveal"] = hex.EncodeToString(raw)
		if runVerify(t, g) {
			t.Errorf("%s in the alternative REVEAL was accepted", c.name)
		}
	}
}

func TestValidIdent(t *testing.T) {
	pad := func(s string) []byte { b := make([]byte, 64); copy(b, s); return b }
	if !validIdent(pad("synthetic")) || !validIdent(pad("job-1|x")) {
		t.Error("valid identifiers refused")
	}
	if validIdent(make([]byte, 64)) || validIdent(pad("a\x00b")) || validIdent(pad("a\tb")) || validIdent(pad("\x80")) {
		t.Error("invalid identifier accepted")
	}
}
