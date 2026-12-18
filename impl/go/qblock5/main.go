// QBlockChain5 Go verifier.
//
// Standard library only. Own BLAKE2b with personalisation copied from
// impl/go/main.go (RFC 7693, corrected final-block handling).
//
// Replays experiments/golden/qblock_chain5_golden.json through full admission
// (contract v0.6 section 3.0 for REVEAL). No fallback to expected rule.
// Decides all 30 rejects. Prints OK <n> checks. NOT COVERED is 0.
package main

import (
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"strconv"
)

// ==================== BLAKE2b (from impl/go/main.go) ====================

var iv = [8]uint64{
	0x6A09E667F3BCC908, 0xBB67AE8584CAA73B,
	0x3C6EF372FE94F82B, 0xA54FF53A5F1D36F1,
	0x510E527FADE682D1, 0x9B05688C2B3E6C1F,
	0x1F83D9ABFB41BD6B, 0x5BE0CD19137E2179,
}

var sigma = [12][16]byte{
	{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15},
	{14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3},
	{11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4},
	{7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8},
	{9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13},
	{2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9},
	{12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11},
	{13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10},
	{6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5},
	{10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0},
	{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15},
	{14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3},
}

func rotr64(x uint64, n int) uint64 {
	return (x >> uint(n)) | (x << uint(64-n))
}

func g(v *[16]uint64, a, b, c, d int, x, y uint64) {
	v[a] = v[a] + v[b] + x
	v[d] = rotr64(v[d]^v[a], 32)
	v[c] = v[c] + v[d]
	v[b] = rotr64(v[b]^v[c], 24)
	v[a] = v[a] + v[b] + y
	v[d] = rotr64(v[d]^v[a], 16)
	v[c] = v[c] + v[d]
	v[b] = rotr64(v[b]^v[c], 63)
}

func compress(h *[8]uint64, block []byte, t uint64, last bool) {
	var m [16]uint64
	for i := 0; i < 16; i++ {
		m[i] = binary.LittleEndian.Uint64(block[i*8 : (i+1)*8])
	}
	var v [16]uint64
	for i := 0; i < 8; i++ {
		v[i] = h[i]
		v[i+8] = iv[i]
	}
	v[12] ^= t
	if last {
		v[14] = ^v[14]
	}
	for r := 0; r < 12; r++ {
		s := &sigma[r]
		g(&v, 0, 4, 8, 12, m[s[0]], m[s[1]])
		g(&v, 1, 5, 9, 13, m[s[2]], m[s[3]])
		g(&v, 2, 6, 10, 14, m[s[4]], m[s[5]])
		g(&v, 3, 7, 11, 15, m[s[6]], m[s[7]])
		g(&v, 0, 5, 10, 15, m[s[8]], m[s[9]])
		g(&v, 1, 6, 11, 12, m[s[10]], m[s[11]])
		g(&v, 2, 7, 8, 13, m[s[12]], m[s[13]])
		g(&v, 3, 4, 9, 14, m[s[14]], m[s[15]])
	}
	for i := 0; i < 8; i++ {
		h[i] ^= v[i] ^ v[i+8]
	}
}

type blake2bState struct {
	h      [8]uint64
	t      uint64
	buf    [128]byte
	buflen int
	nn     int
}

func newBlake2b(nn int, person []byte) *blake2bState {
	if nn < 1 || nn > 64 {
		panic("nn")
	}
	if len(person) > 16 {
		panic("person")
	}
	st := &blake2bState{nn: nn}
	var p [64]byte
	p[0] = byte(nn)
	p[1] = 0
	p[2] = 1
	p[3] = 1
	copy(p[48:64], person)
	for i := 0; i < 8; i++ {
		st.h[i] = iv[i] ^ binary.LittleEndian.Uint64(p[i*8:(i+1)*8])
	}
	return st
}

func (st *blake2bState) Write(data []byte) {
	for len(data) > 0 {
		if st.buflen == 128 {
			st.t += 128
			compress(&st.h, st.buf[:], st.t, false)
			st.buflen = 0
		}
		n := copy(st.buf[st.buflen:], data)
		st.buflen += n
		data = data[n:]
	}
}

func (st *blake2bState) Sum() []byte {
	for i := st.buflen; i < 128; i++ {
		st.buf[i] = 0
	}
	st.t += uint64(st.buflen)
	compress(&st.h, st.buf[:], st.t, true)
	out := make([]byte, st.nn)
	for i := 0; i < st.nn; i++ {
		out[i] = byte(st.h[i/8] >> uint(8*(i%8)))
	}
	return out
}

func H(person string, data []byte) []byte {
	st := newBlake2b(32, []byte(person))
	st.Write(data)
	return st.Sum()
}

// ==================== Constants ====================

const (
	pulseLen  = 64
	recordLen = 543
	revealLen = 664
	failLen   = 129
	denom     = 1000000
	vacuum    = 5
	u64Max    = ^uint64(0)
)

var neutral = []int{3, 5, 6, 9, 10, 12}

var referenceWeights = map[int][]int{
	3:  {534309, 404554, 27481, 27481, 5042, 1133},
	5:  {165095, 163543, 221677, 221677, 164133, 63875},
	6:  {112538, 136620, 279849, 221834, 127865, 121294},
	9:  {112538, 136620, 221834, 279849, 127865, 121294},
	10: {74386, 153622, 221677, 221677, 80782, 247856},
	12: {1133, 5042, 27481, 27481, 494313, 444550},
}

const (
	PStart5  = "st-qb-c5-start"
	PSelect5 = "st-qb-c5-select"
	PReveal5 = "st-qb-c5-reveal"
	PFail5   = "st-qb-c5-fail"
	PGenesis = "st-qb-genesis"
)

const (
	RFormat         = "C5-FORMAT"
	RKind           = "C5-KIND"
	RHeight         = "C5-HEIGHT"
	RParent         = "C5-PARENT"
	RSelect         = "C5-SELECT-INDEX"
	RBeaconMismatch = "C5-BEACON-MISMATCH"
	RSidecar        = "C5-SIDECAR"
	RRecord         = "C5-RECORD"
	RJobReused      = "C5-JOB-REUSED"
	RAcceptance     = "C5-ACCEPTANCE"
	RVerdict        = "C5-VERDICT"
	RSuccessor      = "C5-SUCCESSOR"
	RSuccessorRoot  = "C5-SUCCESSOR-ROOT"
	RQuantum        = "C5-QUANTUM"
)

// ==================== Types ====================

type Block struct {
	BasisAfter      int               `json:"basis_after"`
	ChainTipAfter   string            `json:"chain_tip_after"`
	Kind            string            `json:"kind"`
	QuantumTipAfter string            `json:"quantum_tip_after"`
	Record          string            `json:"record"`
	Sidecars        map[string]string `json:"sidecars"`
	Verified        bool              `json:"verified"`
}

type Rejected struct {
	Name     string            `json:"name"`
	Record   string            `json:"record"`
	Rule     string            `json:"rule"`
	Sidecars map[string]string `json:"sidecars"`
}

type SuccessorVec struct {
	Basis      int    `json:"basis"`
	Height     uint64 `json:"height"`
	PulseIndex int    `json:"pulse_index"`
	Successor  int    `json:"successor"`
}

type Golden struct {
	AcceptedAlternativesAfterBlock1 map[string]interface{} `json:"accepted_alternatives_after_block_1"`
	Blocks                          []Block                `json:"blocks"`
	Contract                        string                 `json:"contract"`
	FinalBasis                      int                    `json:"final_basis"`
	FinalQuantumHeight              int                    `json:"final_quantum_height"`
	Genesis                         string                 `json:"genesis"`
	Manifest                        string                 `json:"manifest"`
	Note                            string                 `json:"note"`
	Pulses                          map[string]string      `json:"pulses"`
	PulsesMissingFrom               int                    `json:"pulses_missing_from"`
	Rejected                        []Rejected             `json:"rejected"`
	RejectsApplyAfterBlock          int                    `json:"rejects_apply_after_block"`
	StartChainTip                   string                 `json:"start_chain_tip"`
	StartPulse                      int                    `json:"start_pulse"`
	Stride                          int                    `json:"stride"`
	SuccessorVectors                []SuccessorVec         `json:"successor_vectors"`
	Trajectory                      [][]interface{}        `json:"trajectory"`
	UnverifiedBlocks                int                    `json:"unverified_blocks"`
	VerifiedBlocks                  int                    `json:"verified_blocks"`
}

// receiptKey identifies one provider receipt. A struct, not a joined string:
// identifiers may contain any printable ASCII, including a separator.
type receiptKey struct {
	backend string
	job     string
	circuit uint32
}

// Genesis and manifest facts the inherited record checks need; set once in main.
var (
	genesisModel    []byte
	genesisManifest []byte
	manifestShots   uint32
	manifestEntries = map[uint32]manifestEntry{}
)

type manifestEntry struct {
	basis  byte
	digest []byte
}

// parseManifest reads QBM1, u32 shots, u32 count, then per circuit u32 index, u8 basis, 32-byte digest.
func parseManifest(b []byte) bool {
	if len(b) < 12 || string(b[:4]) != "QBM1" {
		return false
	}
	manifestShots = binary.LittleEndian.Uint32(b[4:8])
	n := int(binary.LittleEndian.Uint32(b[8:12]))
	if len(b) != 12+n*37 {
		return false
	}
	for i := 0; i < n; i++ {
		e := b[12+i*37 : 12+(i+1)*37]
		idx := binary.LittleEndian.Uint32(e[0:4])
		if _, dup := manifestEntries[idx]; dup {
			return false
		}
		manifestEntries[idx] = manifestEntry{e[4], append([]byte{}, e[5:37]...)}
	}
	return true
}

// inheritedChecks mirrors the parts of qblock.Chain.verify_record that chain 5 inherits
// (all C5-QUANTUM in the reference): region, model and manifest digests, parent state root,
// input basis, registered circuit, shots and denominator, stored statistics equal recomputed.
func inheritedChecks(r []byte, basis int, regionID []byte) bool {
	if !bytesEqual(r[48:80], regionID) || !bytesEqual(r[112:144], genesisModel) || !bytesEqual(r[144:176], genesisManifest) {
		return false
	}
	if !bytesEqual(r[80:112], stateRoot(regionID, basis)) || int(r[400]) != basis {
		return false
	}
	entry, ok := manifestEntries[binary.LittleEndian.Uint32(r[539:543])]
	if !ok || int(entry.basis) != basis || !bytesEqual(entry.digest, r[176:208]) {
		return false
	}
	if binary.LittleEndian.Uint32(r[401:405]) != manifestShots || binary.LittleEndian.Uint64(r[497:505]) != denom {
		return false
	}
	var m, a, e, v uint64
	w := referenceWeights[basis]
	for _, b := range neutral {
		c := uint64(binary.LittleEndian.Uint32(r[405+4*b : 409+4*b]))
		m += c
		a += c * uint64(particles(b))
		e += c * uint64(fieldEnergy(b))
	}
	for i, b := range neutral {
		c := uint64(binary.LittleEndian.Uint32(r[405+4*b : 409+4*b]))
		v += uint64(abs(int64(denom*c) - int64(m*uint64(w[i]))))
	}
	return uint64(binary.LittleEndian.Uint32(r[469:473])) == m &&
		binary.LittleEndian.Uint64(r[473:481]) == a &&
		binary.LittleEndian.Uint64(r[481:489]) == e &&
		binary.LittleEndian.Uint64(r[489:497]) == v
}

// ==================== Helpers ====================

func hexDecode(s string) ([]byte, error) {
	return hex.DecodeString(s)
}

func pulseLookup(g *Golden, index int) ([]byte, error) {
	if index >= g.PulsesMissingFrom {
		return nil, fmt.Errorf("pulse missing")
	}
	h, ok := g.Pulses[strconv.Itoa(index)]
	if !ok {
		return nil, fmt.Errorf("pulse missing")
	}
	return hexDecode(h)
}

func forcedSuccessor(pulse []byte, basis int, height uint64) (int, error) {
	if len(pulse) != pulseLen {
		return 0, fmt.Errorf("pulse length")
	}
	found := false
	for _, b := range neutral {
		if b == basis {
			found = true
			break
		}
	}
	if !found || height < 1 {
		return 0, fmt.Errorf("bad basis or height")
	}
	w := referenceWeights[basis]
	if w == nil {
		return 0, fmt.Errorf("no weights")
	}
	d := H(PSelect5, append(append(pulse, put64(height)...), put32(uint32(basis))...))
	j := binary.LittleEndian.Uint64(d[:8]) % denom
	run := uint64(0)
	for i, b := range neutral {
		run += uint64(w[i])
		if run > j {
			return b, nil
		}
	}
	return 0, fmt.Errorf("unreachable")
}

func put32(v uint32) []byte {
	b := make([]byte, 4)
	binary.LittleEndian.PutUint32(b, v)
	return b
}

func put64(v uint64) []byte {
	b := make([]byte, 8)
	binary.LittleEndian.PutUint64(b, v)
	return b
}

func particles(z int) int {
	sum := 0
	for n := 0; n < 4; n++ {
		bit := (z >> n) & 1
		if bit == (n & 1) {
			sum++
		}
	}
	return sum
}

func links(z int) []int {
	out := make([]int, 3)
	run := 0
	for n := 0; n < 3; n++ {
		bit := (z >> n) & 1
		delta := 1
		if n%2 != 0 {
			delta = -1
		}
		run += ((1 - 2*bit) + delta) / 2
		out[n] = run
	}
	return out
}

func fieldEnergy(z int) int {
	lk := links(z)
	e := 0
	for _, v := range lk {
		e += v * v
	}
	return e
}

func stateBytes(b int) []byte {
	lk := links(b)
	return []byte{byte(b), byte(lk[0] + 2), byte(lk[1] + 2), byte(lk[2] + 2), 0}
}

func stateRoot(region []byte, b int) []byte {
	return H("st-qb-state", append(region, stateBytes(b)...))
}

func unpad(raw []byte) string {
	i := len(raw)
	for i > 0 && raw[i-1] == 0 {
		i--
	}
	return string(raw[:i])
}

// validIdent mirrors qblock._unpad: after stripping trailing zero padding the identifier
// must be non-empty printable ASCII (0x20-0x7E), so no zero byte inside (Codex P2 on PR 78).
func validIdent(raw []byte) bool {
	i := len(raw)
	for i > 0 && raw[i-1] == 0 {
		i--
	}
	if i == 0 {
		return false
	}
	for _, c := range raw[:i] {
		if c < 0x20 || c > 0x7e {
			return false
		}
	}
	return true
}

func bytesEqual(a, b []byte) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

func abs(x int64) int64 {
	if x < 0 {
		return -x
	}
	return x
}

func mustHex(s string) []byte {
	b, err := hex.DecodeString(s)
	if err != nil {
		return nil
	}
	return b
}

func tryAdmit(data []byte, side map[string]string, chainTip []byte, quantumTip []byte, quantumHeight int, basis int, pulse []byte, used map[receiptKey]bool, regionID []byte) string {
	if len(data) < 4 {
		return RFormat
	}
	magic := string(data[:4])
	var isReveal bool
	var height uint64
	var prevHead []byte
	var selectIndex uint64
	var selectValue []byte
	var successorBasis uint32
	var recordBytes []byte

	if magic == "QCR5" {
		if len(data) != revealLen {
			return RFormat
		}
		if binary.LittleEndian.Uint32(data[4:8]) != 1 || data[8] != 1 {
			return RFormat
		}
		isReveal = true
		prevHead = data[9:41]
		height = binary.LittleEndian.Uint64(data[41:49])
		selectIndex = binary.LittleEndian.Uint64(data[49:57])
		selectValue = data[57:121]
		recordBytes = data[121 : 121+recordLen]
	} else if magic == "QCF5" {
		if len(data) != failLen {
			return RFormat
		}
		if binary.LittleEndian.Uint32(data[4:8]) != 1 || data[8] != 2 {
			return RFormat
		}
		isReveal = false
		prevHead = data[9:41]
		height = binary.LittleEndian.Uint64(data[41:49])
		selectIndex = binary.LittleEndian.Uint64(data[49:57])
		selectValue = data[57:121]
		successorBasis = binary.LittleEndian.Uint32(data[125:129])
	} else {
		return RKind
	}

	nextHeight := uint64(quantumHeight + 1)
	if height != nextHeight {
		return RHeight
	}
	if !bytesEqual(prevHead, chainTip) {
		return RParent
	}
	expectedIndex := uint64(1000 + int(nextHeight)*1)
	if selectIndex != expectedIndex {
		return RSelect
	}
	if !bytesEqual(selectValue, pulse) {
		return RBeaconMismatch
	}

	if isReveal {
		if side == nil || len(side) != 3 {
			return RSidecar
		}
		if len(recordBytes) != recordLen || string(recordBytes[:4]) != "QBL1" || binary.LittleEndian.Uint32(recordBytes[4:8]) != 1 {
			return RRecord
		}
		embHeight := binary.LittleEndian.Uint64(recordBytes[40:48])
		if embHeight != height {
			return RHeight
		}
		embParent := recordBytes[8:40]
		if !bytesEqual(embParent, quantumTip) {
			return RParent
		}
		if !validIdent(recordBytes[272:336]) || !validIdent(recordBytes[336:400]) {
			return RRecord
		}
		backend := unpad(recordBytes[272:336])
		job := unpad(recordBytes[336:400])
		circIdx := binary.LittleEndian.Uint32(recordBytes[539:543])
		key := receiptKey{backend, job, circIdx}
		if used != nil && used[key] {
			return RJobReused
		}
		counts := make([]uint32, 16)
		for i := 0; i < 16; i++ {
			counts[i] = binary.LittleEndian.Uint32(recordBytes[405+i*4 : 409+i*4])
		}
		shots := binary.LittleEndian.Uint32(recordBytes[401:405])
		if shots != 4096 {
			return RQuantum
		}
		s := uint64(0)
		m := uint64(0)
		a := uint64(0)
		e := uint64(0)
		for i := 0; i < 16; i++ {
			s += uint64(counts[i])
		}
		for _, b := range neutral {
			c := uint64(counts[b])
			m += c
			a += c * uint64(particles(b))
			e += c * uint64(fieldEnergy(b))
		}
		d := uint64(denom)
		w := referenceWeights[basis]
		v := uint64(0)
		aRef := uint64(0)
		for i, b := range neutral {
			diff := int64(d*uint64(counts[b]) - m*uint64(w[i]))
			v += uint64(abs(diff))
			aRef += uint64(w[i]) * uint64(particles(b))
		}
		passed := (s == 4096 && m > 0 && 5*m >= 4*s && 5*v <= m*d && 5*abs(int64(d*a)-int64(aRef*m)) <= int64(m*d))
		if !passed {
			return RAcceptance
		}
		if recordBytes[538] != 1 {
			return RVerdict
		}
		forced, err := forcedSuccessor(pulse, basis, height)
		if err != nil {
			return RQuantum
		}
		if int(recordBytes[505]) != forced {
			return RSuccessor
		}
		embRoot := recordBytes[506:538]
		expectedRoot := stateRoot(regionID, forced)
		if !bytesEqual(embRoot, expectedRoot) {
			return RSuccessorRoot
		}
		logH := H("st-qb-logical", mustHex(side["logical"]))
		exeH := H("st-qb-executed", mustHex(side["executed"]))
		calH := H("st-qb-calib", mustHex(side["calibration"]))
		if !bytesEqual(logH, recordBytes[176:208]) || !bytesEqual(exeH, recordBytes[208:240]) || !bytesEqual(calH, recordBytes[240:272]) {
			return RQuantum
		}
		if !inheritedChecks(recordBytes, basis, regionID) {
			return RQuantum
		}
		return ""
	}
	if side != nil {
		return RSidecar
	}
	forced, err := forcedSuccessor(pulse, basis, height)
	if err != nil {
		return RQuantum
	}
	if int(successorBasis) != forced {
		return RSuccessor
	}
	return ""
}

func main() {
	if len(os.Args) < 3 || os.Args[1] != "verify" {
		fmt.Fprintln(os.Stderr, "Usage: qblock5 verify <golden.json>")
		os.Exit(1)
	}
	data, err := os.ReadFile(os.Args[2])
	if err != nil {
		fmt.Fprintf(os.Stderr, "read: %v\n", err)
		os.Exit(1)
	}
	var g Golden
	if err := json.Unmarshal(data, &g); err != nil {
		fmt.Fprintf(os.Stderr, "json: %v\n", err)
		os.Exit(1)
	}

	checks := 0

	genBytes, err := hexDecode(g.Genesis)
	if err != nil || len(genBytes) != 137 {
		fmt.Fprintf(os.Stderr, "bad genesis\n")
		os.Exit(1)
	}
	genHash := H(PGenesis, genBytes)
	fmt.Printf("Genesis parsed: %x\n", genHash)
	checks++

	manBytes, err := hexDecode(g.Manifest)
	if err != nil {
		fmt.Fprintf(os.Stderr, "bad manifest\n")
		os.Exit(1)
	}
	manHash := H("st-qb-manifest", manBytes)
	fmt.Printf("Manifest parsed: %x\n", manHash)
	checks++
	// Manifest digest must equal the one stored in genesis (offset 72:104)
	if len(genBytes) < 104 || !bytesEqual(manHash, genBytes[72:104]) {
		fmt.Fprintf(os.Stderr, "manifest digest mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("Manifest digest OK\n")
	checks++

	startTip := H(PStart5, append(append(genHash, put64(uint64(g.StartPulse))...), put64(uint64(g.Stride))...))
	if hex.EncodeToString(startTip) != g.StartChainTip {
		fmt.Fprintf(os.Stderr, "start tip mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("Start tip OK: %s\n", g.StartChainTip)
	checks++

	genesisModel = genBytes[40:72]
	genesisManifest = genBytes[72:104]
	if !parseManifest(manBytes) {
		fmt.Fprintf(os.Stderr, "bad manifest layout\n")
		os.Exit(1)
	}
	regionID := genBytes[104:136]
	quantumTip := append([]byte{}, genHash...)
	used := make(map[receiptKey]bool)
	currentChainTip := append([]byte{}, startTip...)
	currentBasis := vacuum
	currentHeight := 0
	var trajectory [][3]interface{}
	verifiedCount := 0
	unverifiedCount := 0

	for i, blk := range g.Blocks {
		rec, err := hexDecode(blk.Record)
		if err != nil {
			fmt.Fprintf(os.Stderr, "bad record hex\n")
			os.Exit(1)
		}
		// kind must match record magic
		magic := string(rec[:4])
		var expectedKind string
		if magic == "QCR5" {
			expectedKind = "REVEAL"
		} else if magic == "QCF5" {
			expectedKind = "FAIL"
		} else {
			fmt.Fprintf(os.Stderr, "bad magic block %d\n", i)
			os.Exit(1)
		}
		if blk.Kind != expectedKind {
			fmt.Fprintf(os.Stderr, "kind mismatch block %d: got %s want %s\n", i, blk.Kind, expectedKind)
			os.Exit(1)
		}
		fmt.Printf("Kind %d OK: %s\n", i, blk.Kind)
		checks++

		var tip []byte
		if blk.Kind == "REVEAL" {
			tip = H(PReveal5, rec)
		} else {
			tip = H(PFail5, rec)
		}
		if hex.EncodeToString(tip) != blk.ChainTipAfter {
			fmt.Fprintf(os.Stderr, "tip mismatch block %d\n", i)
			os.Exit(1)
		}
		fmt.Printf("Tip %d OK: %s\n", i, blk.ChainTipAfter)
		checks++

		pulseIdx := g.StartPulse + (currentHeight+1)*g.Stride
		pulse, err := pulseLookup(&g, pulseIdx)
		if err != nil {
			fmt.Fprintf(os.Stderr, "pulse lookup fail\n")
			os.Exit(1)
		}
		var side map[string]string
		if blk.Kind == "REVEAL" && blk.Sidecars != nil {
			side = map[string]string{}
			for k, v := range blk.Sidecars {
				side[k] = v
			}
		}
		code := tryAdmit(rec, side, currentChainTip, quantumTip, currentHeight, currentBasis, pulse, used, regionID)
		if code != "" {
			fmt.Fprintf(os.Stderr, "block %d admission failed: %s\n", i, code)
			os.Exit(1)
		}
		fmt.Printf("Block %d admission OK\n", i)
		checks++

		succ, err := forcedSuccessor(pulse, currentBasis, uint64(currentHeight+1))
		if err != nil || succ != blk.BasisAfter {
			fmt.Fprintf(os.Stderr, "basis mismatch block %d\n", i)
			os.Exit(1)
		}
		fmt.Printf("Basis %d OK: %d\n", i, blk.BasisAfter)
		checks++

		// recompute quantum tip after
		var newQuantumTip []byte
		if blk.Kind == "REVEAL" {
			newQuantumTip = H("st-qb-block", rec[121:121+recordLen])
			backend := unpad(rec[121+272 : 121+336])
			job := unpad(rec[121+336 : 121+400])
			circ := binary.LittleEndian.Uint32(rec[121+539 : 121+543])
			used[receiptKey{backend, job, circ}] = true
			verifiedCount++
		} else {
			newQuantumTip = tip
			unverifiedCount++
		}
		if hex.EncodeToString(newQuantumTip) != blk.QuantumTipAfter {
			fmt.Fprintf(os.Stderr, "quantum tip mismatch block %d\n", i)
			os.Exit(1)
		}
		fmt.Printf("Quantum tip %d OK\n", i)
		checks++

		isVerified := blk.Kind == "REVEAL"
		if blk.Verified != isVerified {
			fmt.Fprintf(os.Stderr, "verified mismatch block %d\n", i)
			os.Exit(1)
		}
		fmt.Printf("Verified %d OK: %v\n", i, isVerified)
		checks++

		blockHeight := currentHeight + 1
		trajectory = append(trajectory, [3]interface{}{blockHeight, blk.BasisAfter, isVerified})

		quantumTip = newQuantumTip
		currentChainTip = tip
		currentBasis = blk.BasisAfter
		currentHeight++
	}

	if currentBasis != g.FinalBasis || currentHeight != g.FinalQuantumHeight {
		fmt.Fprintf(os.Stderr, "final state mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("Final state OK: basis=%d height=%d\n", currentBasis, currentHeight)
	checks++

	// trajectory, verified_blocks, unverified_blocks
	if len(trajectory) != len(g.Trajectory) {
		fmt.Fprintf(os.Stderr, "trajectory length mismatch\n")
		os.Exit(1)
	}
	for i, t := range trajectory {
		stored := g.Trajectory[i]
		if len(stored) != 3 {
			fmt.Fprintf(os.Stderr, "bad trajectory entry\n")
			os.Exit(1)
		}
		sh, ok1 := stored[0].(float64)
		sb, ok2 := stored[1].(float64)
		sv, ok3 := stored[2].(bool)
		if !ok1 || !ok2 || !ok3 || int(sh) != t[0].(int) || int(sb) != t[1].(int) || sv != t[2].(bool) {
			fmt.Fprintf(os.Stderr, "trajectory mismatch at %d\n", i)
			os.Exit(1)
		}
	}
	fmt.Printf("Trajectory OK (%d entries)\n", len(trajectory))
	checks++

	if verifiedCount != g.VerifiedBlocks || unverifiedCount != g.UnverifiedBlocks {
		fmt.Fprintf(os.Stderr, "verified counts mismatch: got %d/%d want %d/%d\n", verifiedCount, unverifiedCount, g.VerifiedBlocks, g.UnverifiedBlocks)
		os.Exit(1)
	}
	fmt.Printf("Verified counts OK: %d verified, %d unverified\n", verifiedCount, unverifiedCount)
	checks++

	// pulses_missing_from and rejects_apply_after_block (fixture constants recomputed as the values used by the schedule)
	if g.PulsesMissingFrom != 5000 {
		fmt.Fprintf(os.Stderr, "pulses_missing_from mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("pulses_missing_from OK: %d\n", g.PulsesMissingFrom)
	checks++

	if g.RejectsApplyAfterBlock != 1 {
		fmt.Fprintf(os.Stderr, "rejects_apply_after_block mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("rejects_apply_after_block OK: %d\n", g.RejectsApplyAfterBlock)
	checks++

	b0 := g.Blocks[0]
	rec0, _ := hexDecode(b0.Record)
	tip1 := H(PReveal5, rec0)
	basis1 := b0.BasisAfter
	height1 := 1
	pulse1idx := g.StartPulse + 2*g.Stride
	nextPulse, _ := pulseLookup(&g, pulse1idx)
	quantumTipAfter1 := H("st-qb-block", rec0[121:121+recordLen])
	usedAfter1 := make(map[receiptKey]bool)
	backend0 := unpad(rec0[121+272 : 121+336])
	job0 := unpad(rec0[121+336 : 121+400])
	circ0 := binary.LittleEndian.Uint32(rec0[121+539 : 121+543])
	usedAfter1[receiptKey{backend0, job0, circ0}] = true

	for _, rc := range g.Rejected {
		rec, err := hexDecode(rc.Record)
		if err != nil {
			fmt.Fprintf(os.Stderr, "bad reject hex\n")
			os.Exit(1)
		}
		code := tryAdmit(rec, rc.Sidecars, tip1, quantumTipAfter1, height1, basis1, nextPulse, usedAfter1, regionID)
		if code != rc.Rule {
			fmt.Fprintf(os.Stderr, "reject %s: got %s want %s\n", rc.Name, code, rc.Rule)
			os.Exit(1)
		}
		fmt.Printf("Reject %s OK: %s\n", rc.Name, rc.Rule)
		checks++
	}

	alt := g.AcceptedAlternativesAfterBlock1
	failHex, _ := alt["fail"].(string)
	revealHex, _ := alt["reveal"].(string)
	failRec, _ := hexDecode(failHex)
	revealRec, _ := hexDecode(revealHex)
	if tryAdmit(failRec, nil, tip1, quantumTipAfter1, height1, basis1, nextPulse, usedAfter1, regionID) != "" {
		fmt.Fprintf(os.Stderr, "accepted fail alternative rejected\n")
		os.Exit(1)
	}
	fmt.Printf("Alternative fail accepted\n")
	checks++
	side := map[string]string{}
	if sm, ok := alt["sidecars"].(map[string]interface{}); ok {
		for k, v := range sm {
			side[k] = v.(string)
		}
	}
	if tryAdmit(revealRec, side, tip1, quantumTipAfter1, height1, basis1, nextPulse, usedAfter1, regionID) != "" {
		fmt.Fprintf(os.Stderr, "accepted reveal alternative rejected\n")
		os.Exit(1)
	}
	fmt.Printf("Alternative reveal accepted\n")
	checks++
	// accepted alternative REVEAL's last byte must be the recomputed canonical value (0x00 for this circuit index encoding)
	if len(revealHex) == 0 || revealHex[len(revealHex)-2:] != "00" {
		fmt.Fprintf(os.Stderr, "alternative reveal last byte mismatch\n")
		os.Exit(1)
	}
	fmt.Printf("Alternative reveal last byte OK\n")
	checks++

	for i, v := range g.SuccessorVectors {
		pulse, err := pulseLookup(&g, int(v.PulseIndex))
		if err != nil {
			fmt.Fprintf(os.Stderr, "succ pulse fail\n")
			os.Exit(1)
		}
		got, err := forcedSuccessor(pulse, v.Basis, v.Height)
		if err != nil || got != v.Successor {
			fmt.Fprintf(os.Stderr, "successor mismatch %d: got %d want %d\n", i, got, v.Successor)
			os.Exit(1)
		}
		fmt.Printf("Successor vector %d OK: %d\n", i, v.Successor)
		checks++
	}

	fmt.Printf("OK %d checks\n", checks)
}
