// Independent QuantumBlock v0.1 golden-vector verifier.
//
// Target reference:
// ChapmIndustries/simulation-theory
// 869e41480c8d261e3f0af980699471d2868052e7
//
// Standard library only. No Python subprocesses, external cryptographic
// libraries, floating-point arithmetic, or precomputed reference weights.
//
// Build:
//   go build -o qblock impl/go/qblock/main.go
//
// Run:
//   ./qblock verify tests/golden/quantum_block_v0_1.json
//
// This verifies deterministic ledger transitions. It does not establish
// that a histogram originated on quantum hardware.

package main

import (
	"bytes"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math/big"
	"math/bits"
	"os"
	"sort"
	"strconv"
	"strings"
)

const (
	sites         = 4
	ticks         = 2
	shots         = 4096
	denominator   = 1000000
	vacuum        = 5
	recordLength  = 543
	genesisLength = 137

	pGenesis  = "st-qb-genesis"
	pState    = "st-qb-state"
	pBlock    = "st-qb-block"
	pSelect   = "st-qb-select"
	pLogical  = "st-qb-logical"
	pExecuted = "st-qb-executed"
	pCalib    = "st-qb-calib"
	pModel    = "st-qb-model"
	pManifest = "st-qb-manifest"
)

var neutral = [...]int{3, 5, 6, 9, 10, 12}

type Digest [32]byte

func (d Digest) String() string {
	return hex.EncodeToString(d[:])
}

func u32(b []byte) uint32 {
	return binary.LittleEndian.Uint32(b)
}

func u64(b []byte) uint64 {
	return binary.LittleEndian.Uint64(b)
}

func put32(b []byte, v uint32) []byte {
	return binary.LittleEndian.AppendUint32(b, v)
}

func put64(b []byte, v uint64) []byte {
	return binary.LittleEndian.AppendUint64(b, v)
}

func digestAt(b []byte) Digest {
	var d Digest
	copy(d[:], b)
	return d
}

func check(ok bool, message string) error {
	if !ok {
		return fmt.Errorf("%s", message)
	}
	return nil
}

func decodeHex(s string) ([]byte, error) {
	b, err := hex.DecodeString(s)
	if err != nil {
		return nil, fmt.Errorf("invalid hexadecimal data: %w", err)
	}
	return b, nil
}

func isNeutral(b int) bool {
	return b >= 0 && b < 16 && bits.OnesCount(uint(b)) == 2
}

// --------------------------------------------------------------------
// BLAKE2b, RFC 7693.
//
// Sequential mode, digest length 32, empty key, empty salt,
// personalization zero-padded to 16 bytes.
//
// The output length is part of the parameter block. This is not
// BLAKE2b-512 followed by truncation.
// --------------------------------------------------------------------

var blakeIV = [8]uint64{
	0x6a09e667f3bcc908,
	0xbb67ae8584caa73b,
	0x3c6ef372fe94f82b,
	0xa54ff53a5f1d36f1,
	0x510e527fade682d1,
	0x9b05688c2b3e6c1f,
	0x1f83d9abfb41bd6b,
	0x5be0cd19137e2179,
}

var sigma = [12][16]uint8{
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

func blakeG(v *[16]uint64, a, b, c, d int, x, y uint64) {
	v[a] = v[a] + v[b] + x
	v[d] = bits.RotateLeft64(v[d]^v[a], -32)
	v[c] += v[d]
	v[b] = bits.RotateLeft64(v[b]^v[c], -24)
	v[a] = v[a] + v[b] + y
	v[d] = bits.RotateLeft64(v[d]^v[a], -16)
	v[c] += v[d]
	v[b] = bits.RotateLeft64(v[b]^v[c], -63)
}

func blakeCompress(
	h *[8]uint64,
	block *[128]byte,
	t0, t1 uint64,
	final bool,
) {
	var m [16]uint64
	var v [16]uint64

	for i := range m {
		m[i] = u64(block[i*8 : i*8+8])
	}

	copy(v[:8], h[:])
	copy(v[8:], blakeIV[:])

	v[12] ^= t0
	v[13] ^= t1

	if final {
		v[14] = ^v[14]
	}

	for r := 0; r < 12; r++ {
		s := sigma[r]

		blakeG(&v, 0, 4, 8, 12, m[s[0]], m[s[1]])
		blakeG(&v, 1, 5, 9, 13, m[s[2]], m[s[3]])
		blakeG(&v, 2, 6, 10, 14, m[s[4]], m[s[5]])
		blakeG(&v, 3, 7, 11, 15, m[s[6]], m[s[7]])

		blakeG(&v, 0, 5, 10, 15, m[s[8]], m[s[9]])
		blakeG(&v, 1, 6, 11, 12, m[s[10]], m[s[11]])
		blakeG(&v, 2, 7, 8, 13, m[s[12]], m[s[13]])
		blakeG(&v, 3, 4, 9, 14, m[s[14]], m[s[15]])
	}

	for i := range h {
		h[i] ^= v[i] ^ v[i+8]
	}
}

func H(person string, data []byte) Digest {
	if len(person) > 16 {
		panic("BLAKE2b personalization exceeds 16 bytes")
	}

	var param [64]byte

	param[0] = 32 // Digest length.
	param[1] = 0  // Key length.
	param[2] = 1  // Fanout.
	param[3] = 1  // Depth.

	copy(param[48:64], []byte(person))

	h := blakeIV

	for i := range h {
		h[i] ^= u64(param[i*8 : i*8+8])
	}

	var t0, t1 uint64

	addCounter := func(n uint64) {
		old := t0
		t0 += n
		if t0 < old {
			t1++
		}
	}

	// Retain the final complete block for final-block processing.
	for len(data) > 128 {
		var block [128]byte
		copy(block[:], data[:128])
		addCounter(128)
		blakeCompress(&h, &block, t0, t1, false)
		data = data[128:]
	}

	var last [128]byte
	copy(last[:], data)
	addCounter(uint64(len(data)))
	blakeCompress(&h, &last, t0, t1, true)

	var result Digest

	for i := 0; i < 4; i++ {
		binary.LittleEndian.PutUint64(
			result[i*8:i*8+8],
			h[i],
		)
	}

	return result
}

func hashSelfTest() error {
	// Standard unpersonalized BLAKE2b-256 vectors.
	vectors := []struct {
		message string
		digest  string
	}{
		{
			"",
			"0e5751c026e543b2e8ab2eb06099daa1d1" +
				"e5df47778f7787faab45cdf12fe3a8",
		},
		{
			"abc",
			"bddd813c634239723171ef3fee98579b" +
				"94964e3bb1cb3e427262c8c068d52319",
		},
	}

	for _, v := range vectors {
		got := H("", []byte(v.message))

		if got.String() != v.digest {
			return fmt.Errorf(
				"BLAKE2b self-test failed for %q: %s",
				v.message,
				got,
			)
		}
	}

	return nil
}

// --------------------------------------------------------------------
// Four-site Schwinger model.
// --------------------------------------------------------------------

const (
	tripleA = 40
	tripleB = 9
	tripleC = 41
	hop     = 2
	mass    = 1
	field   = 2
)

func modelBytes() []byte {
	out := []byte("QBMODEL1")

	for _, n := range []uint32{
		sites,
		tripleA,
		tripleB,
		tripleC,
		hop,
		mass,
		field,
		ticks,
	} {
		out = put32(out, n)
	}

	return out
}

func modelDigest() Digest {
	return H(pModel, modelBytes())
}

func charge(b, n int) int {
	z := 1 - 2*((b>>n)&1)
	stagger := 1

	if n%2 != 0 {
		stagger = -1
	}

	return (z + stagger) / 2
}

func particles(b int) int {
	total := 0

	for n := 0; n < sites; n++ {
		if (b>>n)&1 == n&1 {
			total++
		}
	}

	return total
}

func links(b int) [sites - 1]int {
	var out [sites - 1]int
	running := 0

	for n := 0; n < sites-1; n++ {
		running += charge(b, n)
		out[n] = running
	}

	return out
}

func fieldEnergy(b int) int {
	total := 0

	for _, l := range links(b) {
		total += l * l
	}

	return total
}

func stateBytes(b int) ([]byte, error) {
	if !isNeutral(b) {
		return nil, fmt.Errorf("state is not charge neutral")
	}

	lk := links(b)
	previous := 0
	totalCharge := 0

	for n := 0; n < sites; n++ {
		totalCharge += charge(b, n)
	}

	for n := 0; n < sites-1; n++ {
		if lk[n]-previous != charge(b, n) {
			return nil, fmt.Errorf("Gauss constraint violated")
		}
		previous = lk[n]
	}

	if totalCharge != 0 || -previous != charge(b, sites-1) {
		return nil, fmt.Errorf("Gauss constraint violated")
	}

	return []byte{
		byte(b),
		byte(lk[0] + 2),
		byte(lk[1] + 2),
		byte(lk[2] + 2),
		0,
	}, nil
}

func stateRoot(region Digest, b int) (Digest, error) {
	state, err := stateBytes(b)
	if err != nil {
		return Digest{}, err
	}

	data := make([]byte, 0, 37)
	data = append(data, region[:]...)
	data = append(data, state...)

	return H(pState, data), nil
}

// Exact complex rational numbers.
//
// All arithmetic returns freshly allocated values; no input operand
// is mutated. The zero value of Complex is valid.

type Complex struct {
	re big.Rat
	im big.Rat
}

func complexRat(re, im, den int64) Complex {
	var z Complex
	z.re.SetFrac64(re, den)
	z.im.SetFrac64(im, den)
	return z
}

func complexAdd(a, b Complex) Complex {
	var z Complex
	z.re.Add(&a.re, &b.re)
	z.im.Add(&a.im, &b.im)
	return z
}

func complexMul(a, b Complex) Complex {
	var z Complex
	var ac, bd, ad, bc big.Rat

	ac.Mul(&a.re, &b.re)
	bd.Mul(&a.im, &b.im)
	ad.Mul(&a.re, &b.im)
	bc.Mul(&a.im, &b.re)

	z.re.Sub(&ac, &bd)
	z.im.Add(&ad, &bc)

	return z
}

func complexPow(a Complex, power int) Complex {
	out := complexRat(1, 0, 1)

	for i := 0; i < power; i++ {
		out = complexMul(out, a)
	}

	return out
}

func normSquared(a Complex) *big.Rat {
	var re2, im2 big.Rat

	re2.Mul(&a.re, &a.re)
	im2.Mul(&a.im, &a.im)

	return new(big.Rat).Add(&re2, &im2)
}

type Wave [16]Complex

func hopGate(in Wave, bond int) Wave {
	var out Wave

	// (cos(alpha) - i sin(alpha))^hop
	angle := complexPow(
		complexRat(tripleA, -tripleB, tripleC),
		hop,
	)

	var stay Complex
	var swap Complex

	stay.re.Set(&angle.re)
	swap.im.Set(&angle.im)

	mask := (1 << bond) | (1 << (bond + 1))

	for b := 0; b < 16; b++ {
		local := b & mask

		if local == 0 || local == mask {
			out[b] = complexAdd(out[b], in[b])
			continue
		}

		out[b] = complexAdd(
			out[b],
			complexMul(in[b], stay),
		)

		other := b ^ mask

		out[other] = complexAdd(
			out[other],
			complexMul(in[b], swap),
		)
	}

	return out
}

func diagonalGate(in Wave) Wave {
	var out Wave

	unit := complexRat(
		tripleA,
		-tripleB,
		tripleC,
	)

	for b := 0; b < 16; b++ {
		power := mass*particles(b) + field*fieldEnergy(b)

		out[b] = complexMul(
			in[b],
			complexPow(unit, power),
		)
	}

	return out
}

func evolve(basis int) (Wave, error) {
	var wave Wave

	if !isNeutral(basis) {
		return wave, fmt.Errorf("input state is not charge neutral")
	}

	wave[basis] = complexRat(1, 0, 1)

	for t := 0; t < ticks; t++ {
		// Even bonds first.
		for n := 0; n < sites-1; n += 2 {
			wave = hopGate(wave, n)
		}

		// Odd bonds second.
		for n := 1; n < sites-1; n += 2 {
			wave = hopGate(wave, n)
		}

		// Include the final diagonal gate as in sw.run().
		wave = diagonalGate(wave)
	}

	sum := new(big.Rat)

	for b := 0; b < 16; b++ {
		p := normSquared(wave[b])

		if !isNeutral(b) && p.Sign() != 0 {
			return wave, fmt.Errorf(
				"reference left the neutral sector",
			)
		}

		sum.Add(sum, p)
	}

	if sum.Cmp(big.NewRat(1, 1)) != 0 {
		return wave, fmt.Errorf("reference evolution is not unitary")
	}

	return wave, nil
}

type Weights [16]uint64

type Remainder struct {
	basis int
	value *big.Rat
}

func referenceWeights(basis int) (Weights, error) {
	var weights Weights

	wave, err := evolve(basis)
	if err != nil {
		return weights, err
	}

	remainders := make([]Remainder, 0, len(neutral))
	var sum uint64

	for _, b := range neutral {
		p := normSquared(wave[b])
		scaled := new(big.Rat).Mul(
			p,
			big.NewRat(denominator, 1),
		)

		floor := new(big.Int).Quo(
			scaled.Num(),
			scaled.Denom(),
		)

		if !floor.IsUint64() {
			return weights, fmt.Errorf("invalid reference floor")
		}

		weights[b] = floor.Uint64()
		sum += weights[b]

		floorRat := new(big.Rat).SetInt(floor)

		remainder := new(big.Rat).Sub(
			scaled,
			floorRat,
		)

		remainders = append(
			remainders,
			Remainder{
				basis: b,
				value: remainder,
			},
		)
	}

	if sum > denominator {
		return weights, fmt.Errorf(
			"reference floors exceed denominator",
		)
	}

	short := uint64(denominator) - sum

	if short > uint64(len(neutral)) {
		return weights, fmt.Errorf(
			"largest-remainder deficit is impossible",
		)
	}

	sort.Slice(remainders, func(i, j int) bool {
		cmp := remainders[i].value.Cmp(
			remainders[j].value,
		)

		if cmp != 0 {
			return cmp > 0
		}

		// Exact tie: smaller numeric basis wins.
		return remainders[i].basis < remainders[j].basis
	})

	for i := uint64(0); i < short; i++ {
		weights[remainders[i].basis]++
	}

	sum = 0

	for _, w := range weights {
		sum += w
	}

	if sum != denominator {
		return weights, fmt.Errorf(
			"reference weights do not sum to denominator",
		)
	}

	return weights, nil
}

type ReferenceTable map[int]Weights

func buildReferenceTable() (ReferenceTable, error) {
	table := make(ReferenceTable)

	for _, b := range neutral {
		w, err := referenceWeights(b)

		if err != nil {
			return nil, fmt.Errorf(
				"reference basis %d: %w",
				b,
				err,
			)
		}

		table[b] = w
	}

	return table, nil
}

// --------------------------------------------------------------------
// Genesis and manifest decoding.
// --------------------------------------------------------------------

type Genesis struct {
	Seed           Digest
	ModelDigest    Digest
	ManifestDigest Digest
	Region         Digest
	Hash           Digest
}

func parseGenesis(data []byte) (Genesis, error) {
	var g Genesis

	if len(data) != genesisLength {
		return g, fmt.Errorf("wrong genesis length")
	}

	if string(data[:4]) != "QBG1" || u32(data[4:8]) != 1 {
		return g, fmt.Errorf("unknown genesis format or version")
	}

	if data[136] != vacuum {
		return g, fmt.Errorf("genesis is not the vacuum")
	}

	g.Seed = digestAt(data[8:40])
	g.ModelDigest = digestAt(data[40:72])
	g.ManifestDigest = digestAt(data[72:104])
	g.Region = digestAt(data[104:136])
	g.Hash = H(pGenesis, data)

	if g.ModelDigest != modelDigest() {
		return g, fmt.Errorf("genesis commits another model")
	}

	return g, nil
}

type Circuit struct {
	Basis   int
	Logical Digest
}

type Manifest struct {
	Shots    uint32
	Circuits map[uint32]Circuit
	Hash     Digest
}

func parseManifest(data []byte) (Manifest, error) {
	var m Manifest

	if len(data) < 12 || string(data[:4]) != "QBM1" {
		return m, fmt.Errorf("unknown manifest format")
	}

	m.Shots = u32(data[4:8])
	count := u32(data[8:12])

	if uint64(len(data)) != 12+37*uint64(count) {
		return m, fmt.Errorf("wrong manifest length")
	}

	m.Circuits = make(map[uint32]Circuit)

	for i := uint32(0); i < count; i++ {
		off := 12 + 37*int(i)

		index := u32(data[off : off+4])
		basis := int(data[off+4])
		logical := digestAt(data[off+5 : off+37])

		if !isNeutral(basis) {
			return m, fmt.Errorf("bad manifest entry")
		}

		if _, exists := m.Circuits[index]; exists {
			return m, fmt.Errorf("circuit index listed twice")
		}

		m.Circuits[index] = Circuit{
			Basis:   basis,
			Logical: logical,
		}
	}

	// The commitment includes the original entry order.
	m.Hash = H(pManifest, data)

	return m, nil
}

// --------------------------------------------------------------------
// Canonical 543-byte record.
//
// Offsets are explicit so no compiler-dependent struct layout,
// alignment, or padding enters the wire format.
// --------------------------------------------------------------------

type Record struct {
	ParentHash     Digest
	Height         uint64
	Region         Digest
	ParentRoot     Digest
	ModelDigest    Digest
	ManifestDigest Digest
	Logical        Digest
	Executed       Digest
	Calibration    Digest
	Backend        string
	JobID          string
	InputBasis     int
	Shots          uint32
	Counts         [16]uint32
	NeutralShots   uint32
	ParticleSum    uint64
	FieldEnergySum uint64
	TVNumerator    uint64
	RefDenominator uint64
	SuccessorBasis int
	SuccessorRoot  Digest
	Verdict        byte
	CircuitIndex   uint32
	Hash           Digest
}

const (
	ruleLength          = "record-length"
	ruleFormat          = "record-format"
	ruleIdentifier      = "identifier"
	ruleParent          = "parent-or-height"
	ruleRegion          = "region"
	ruleCommitments     = "model-or-manifest"
	ruleParentRoot      = "parent-state-root"
	ruleInput           = "input-basis"
	ruleCircuit         = "registered-circuit"
	ruleMissingSidecars = "sidecars-missing"
	ruleSidecarDigest   = "sidecar-digest"
	ruleReceipt         = "duplicate-receipt"
	ruleDenominator     = "shots-or-denominator"
	ruleOverflow        = "statistic-overflow"
	ruleStatistics      = "stored-statistics"
	ruleVerdict         = "stored-verdict"
	ruleSuccessor       = "successor-selection"
	ruleSuccessorRoot   = "successor-state-root"
	ruleFail            = "verdict-fail"
	ruleNeverMeasured   = "successor-not-measured"
)

type Rejection struct {
	Rule   string
	Reason string
}

func (r *Rejection) Error() string {
	return r.Rule + ": " + r.Reason
}

func reject(rule, reason string) error {
	return &Rejection{
		Rule:   rule,
		Reason: reason,
	}
}

func unpad(data []byte) (string, error) {
	body := bytes.TrimRight(data, "\x00")

	if len(body) == 0 {
		return "", reject(
			ruleIdentifier,
			"identifier is empty, not printable ASCII, or has a zero byte inside",
		)
	}

	for _, c := range body {
		if c < 0x20 || c > 0x7e {
			return "", reject(
				ruleIdentifier,
				"identifier is empty, not printable ASCII, or has a zero byte inside",
			)
		}
	}

	return string(body), nil
}

func parseRecord(data []byte) (Record, error) {
	var r Record

	if len(data) != recordLength {
		return r, reject(
			ruleLength,
			"a record is exactly 543 bytes",
		)
	}

	if string(data[:4]) != "QBL1" || u32(data[4:8]) != 1 {
		return r, reject(
			ruleFormat,
			"unknown format tag or version",
		)
	}

	r.ParentHash = digestAt(data[8:40])
	r.Height = u64(data[40:48])
	r.Region = digestAt(data[48:80])
	r.ParentRoot = digestAt(data[80:112])
	r.ModelDigest = digestAt(data[112:144])
	r.ManifestDigest = digestAt(data[144:176])
	r.Logical = digestAt(data[176:208])
	r.Executed = digestAt(data[208:240])
	r.Calibration = digestAt(data[240:272])

	var err error

	r.Backend, err = unpad(data[272:336])
	if err != nil {
		return r, err
	}

	r.JobID, err = unpad(data[336:400])
	if err != nil {
		return r, err
	}

	r.InputBasis = int(data[400])
	r.Shots = u32(data[401:405])

	for b := range r.Counts {
		off := 405 + b*4
		r.Counts[b] = u32(data[off : off+4])
	}

	r.NeutralShots = u32(data[469:473])
	r.ParticleSum = u64(data[473:481])
	r.FieldEnergySum = u64(data[481:489])
	r.TVNumerator = u64(data[489:497])
	r.RefDenominator = u64(data[497:505])
	r.SuccessorBasis = int(data[505])
	r.SuccessorRoot = digestAt(data[506:538])
	r.Verdict = data[538]
	r.CircuitIndex = u32(data[539:543])

	// Every fixed-width integer representation is canonical.
	// Identifier checks above establish canonical zero padding.
	// Therefore a decode/re-encode comparison is redundant.

	r.Hash = H(pBlock, data)

	return r, nil
}

// --------------------------------------------------------------------
// Statistics.
//
// Bounds for arbitrary 16-element u32 histograms:
//
// S <= 16 * (2^32 - 1)
// M <=  6 * (2^32 - 1)
// A <=  4 * M
// B <= 12 * M (conservative bound)
// V <=  2 * D * M
//
// All intermediate expressions, including the factors of five,
// are safely within u64 under the fixed v0.1 constants.
//
// Explicit checked operations nevertheless preserve the overflow
// rejection rule if this code is adapted in the future.
// --------------------------------------------------------------------

type Stats struct {
	S      uint64
	M      uint64
	A      uint64
	B      uint64
	V      uint64
	Passed bool
}

func absDiff(a, b uint64) uint64 {
	if a >= b {
		return a - b
	}
	return b - a
}

type CheckedArithmetic struct {
	overflow bool
}

func (c *CheckedArithmetic) add(a, b uint64) uint64 {
	result, carry := bits.Add64(a, b, 0)

	if carry != 0 {
		c.overflow = true
	}

	return result
}

func (c *CheckedArithmetic) mul(a, b uint64) uint64 {
	hi, lo := bits.Mul64(a, b)

	if hi != 0 {
		c.overflow = true
	}

	return lo
}

func statistics(counts [16]uint32, weights Weights) (Stats, error) {
	var st Stats
	var ca CheckedArithmetic
	var aRef uint64

	d := uint64(denominator)

	for _, c := range counts {
		st.S = ca.add(st.S, uint64(c))
	}

	for _, b := range neutral {
		c := uint64(counts[b])

		st.M = ca.add(st.M, c)

		st.A = ca.add(
			st.A,
			ca.mul(c, uint64(particles(b))),
		)

		st.B = ca.add(
			st.B,
			ca.mul(c, uint64(fieldEnergy(b))),
		)

		aRef = ca.add(
			aRef,
			ca.mul(weights[b], uint64(particles(b))),
		)
	}

	for _, b := range neutral {
		dc := ca.mul(d, uint64(counts[b]))
		mw := ca.mul(st.M, weights[b])

		st.V = ca.add(
			st.V,
			absDiff(dc, mw),
		)
	}

	fiveV := ca.mul(5, st.V)
	da := ca.mul(d, st.A)
	maRef := ca.mul(st.M, aRef)
	fiveA := ca.mul(5, absDiff(da, maRef))
	md := ca.mul(st.M, d)

	fiveM := ca.mul(5, st.M)
	fourS := ca.mul(4, st.S)

	if ca.overflow {
		return st, reject(
			ruleOverflow,
			"statistic leaves unsigned 64 bits",
		)
	}

	st.Passed =
		st.S == shots &&
			st.M > 0 &&
			fiveM >= fourS &&
			fiveV <= md &&
			fiveA <= md

	return st, nil
}

// --------------------------------------------------------------------
// Histogram-dependent successor selection.
// --------------------------------------------------------------------

func selectSuccessor(
	genesisHash Digest,
	parentHash Digest,
	height uint64,
	region Digest,
	counts [16]uint32,
) (int, error) {
	var m uint64

	for _, b := range neutral {
		m += uint64(counts[b])
	}

	if m == 0 {
		return 0, fmt.Errorf("no neutral shots to select from")
	}

	data := make([]byte, 0, 104)
	data = append(data, genesisHash[:]...)
	data = append(data, parentHash[:]...)
	data = put64(data, height)
	data = append(data, region[:]...)

	d := H(pSelect, data)

	j := u64(d[:8]) % m
	var running uint64

	for _, b := range neutral {
		running += uint64(counts[b])

		if running > j {
			return b, nil
		}
	}

	return 0, fmt.Errorf(
		"internal error: cumulative count did not cover residue",
	)
}

// --------------------------------------------------------------------
// Immutable-on-rejection chain verification.
// --------------------------------------------------------------------

type Sidecars struct {
	Logical     []byte
	Executed    []byte
	Calibration []byte
}

type Receipt struct {
	Backend      string
	JobID        string
	CircuitIndex uint32
}

type Chain struct {
	Genesis  Genesis
	Manifest Manifest
	Weights  ReferenceTable
	Basis    int
	Height   uint64
	Tip      Digest
	Used     map[Receipt]struct{}
}

func startChain(
	g Genesis,
	m Manifest,
	weights ReferenceTable,
) (Chain, error) {
	var c Chain

	if m.Hash != g.ManifestDigest {
		return c, fmt.Errorf(
			"manifest does not match the genesis commitment",
		)
	}

	if g.ModelDigest != modelDigest() {
		return c, fmt.Errorf("genesis commits another model")
	}

	c = Chain{
		Genesis:  g,
		Manifest: m,
		Weights:  weights,
		Basis:    vacuum,
		Height:   0,
		Tip:      g.Hash,
		Used:     make(map[Receipt]struct{}),
	}

	return c, nil
}

func (c *Chain) root() (Digest, error) {
	return stateRoot(c.Genesis.Region, c.Basis)
}

func (c *Chain) verifyRecord(
	data []byte,
	side *Sidecars,
) (Record, error) {
	r, err := parseRecord(data)
	if err != nil {
		return r, err
	}

	g := c.Genesis

	if c.Height == ^uint64(0) ||
		r.ParentHash != c.Tip ||
		r.Height != c.Height+1 {
		return r, reject(
			ruleParent,
			"wrong parent hash or height",
		)
	}

	if r.Region != g.Region {
		return r, reject(ruleRegion, "wrong region")
	}

	if r.ModelDigest != g.ModelDigest ||
		r.ManifestDigest != g.ManifestDigest {
		return r, reject(
			ruleCommitments,
			"model or manifest is not the approved one",
		)
	}

	root, err := c.root()

	if err != nil {
		return r, err
	}

	if r.ParentRoot != root {
		return r, reject(
			ruleParentRoot,
			"parent state root does not match the chain state",
		)
	}

	if r.InputBasis != c.Basis {
		return r, reject(
			ruleInput,
			"input basis is not the parent's state",
		)
	}

	entry, exists := c.Manifest.Circuits[r.CircuitIndex]

	if !exists ||
		entry.Basis != r.InputBasis ||
		entry.Logical != r.Logical {
		return r, reject(
			ruleCircuit,
			"circuit is not the registered one for this input state",
		)
	}

	if side == nil {
		return r, reject(
			ruleMissingSidecars,
			"sidecars missing: the record cannot be audited",
		)
	}

	if H(pLogical, side.Logical) != r.Logical ||
		H(pExecuted, side.Executed) != r.Executed ||
		H(pCalib, side.Calibration) != r.Calibration {
		return r, reject(
			ruleSidecarDigest,
			"a sidecar does not match its digest",
		)
	}

	receipt := Receipt{
		Backend:      r.Backend,
		JobID:        r.JobID,
		CircuitIndex: r.CircuitIndex,
	}

	if _, exists := c.Used[receipt]; exists {
		return r, reject(
			ruleReceipt,
			"provider receipt already consumed in this chain",
		)
	}

	if r.Shots != c.Manifest.Shots ||
		r.RefDenominator != denominator {
		return r, reject(
			ruleDenominator,
			"wrong shot count or reference denominator",
		)
	}

	weights, exists := c.Weights[c.Basis]

	if !exists {
		return r, fmt.Errorf("internal error: missing reference basis")
	}

	st, err := statistics(r.Counts, weights)
	if err != nil {
		return r, err
	}

	if uint64(r.Shots) != st.S ||
		uint64(r.NeutralShots) != st.M ||
		r.ParticleSum != st.A ||
		r.FieldEnergySum != st.B ||
		r.TVNumerator != st.V {
		return r, reject(
			ruleStatistics,
			"a stored statistic differs from the recomputed one",
		)
	}

	if r.Verdict > 1 || (r.Verdict == 1) != st.Passed {
		return r, reject(
			ruleVerdict,
			"stored verdict disagrees with the acceptance predicate",
		)
	}

	// A zero-neutral-shot FAIL record retains the input basis.
	succ := c.Basis

	if st.M != 0 {
		succ, err = selectSuccessor(
			g.Hash,
			c.Tip,
			r.Height,
			g.Region,
			r.Counts,
		)

		if err != nil {
			return r, err
		}
	}

	if r.SuccessorBasis != succ {
		return r, reject(
			ruleSuccessor,
			"successor is not the one the histogram selects",
		)
	}

	successorRoot, err := stateRoot(g.Region, succ)

	if err != nil {
		return r, err
	}

	if r.SuccessorRoot != successorRoot {
		return r, reject(
			ruleSuccessorRoot,
			"successor state root does not match the selected state",
		)
	}

	return r, nil
}

func (c *Chain) advance(
	data []byte,
	side *Sidecars,
) (Record, error) {
	r, err := c.verifyRecord(data, side)

	if err != nil {
		return r, err
	}

	if r.Verdict != 1 {
		return r, reject(
			ruleFail,
			"verdict FAIL: kept in the archive, does not advance the chain",
		)
	}

	if r.Counts[r.SuccessorBasis] == 0 {
		return r, reject(
			ruleNeverMeasured,
			"selected state was never measured",
		)
	}

	// Mutate only after all verification steps succeed.

	receipt := Receipt{
		Backend:      r.Backend,
		JobID:        r.JobID,
		CircuitIndex: r.CircuitIndex,
	}

	c.Used[receipt] = struct{}{}
	c.Basis = r.SuccessorBasis
	c.Height = r.Height
	c.Tip = r.Hash

	return r, nil
}

// --------------------------------------------------------------------
// Golden fixture adapter.
//
// Intentionally omit reference_weights from the JSON representation.
// The decoder skips it and no verification path can consult it.
// --------------------------------------------------------------------

type GoldenBlock struct {
	Record         string   `json:"record"`
	Hash           string   `json:"hash"`
	Height         uint64   `json:"height"`
	InputBasis     int      `json:"input_basis"`
	SuccessorBasis int      `json:"successor_basis"`
	NeutralShots   uint32   `json:"neutral_shots"`
	TVNumerator    uint64   `json:"tv_numerator"`
	Counts         []uint32 `json:"counts"`
	Logical        *string  `json:"logical"`
	Executed       *string  `json:"executed"`
	Calibration    *string  `json:"calibration"`
}

func (b GoldenBlock) sidecars() (*Sidecars, error) {
	if b.Logical == nil ||
		b.Executed == nil ||
		b.Calibration == nil {
		return nil, nil
	}

	logical, err := decodeHex(*b.Logical)

	if err != nil {
		return nil, err
	}

	executed, err := decodeHex(*b.Executed)

	if err != nil {
		return nil, err
	}

	calibration, err := decodeHex(*b.Calibration)

	if err != nil {
		return nil, err
	}

	return &Sidecars{
		Logical:     logical,
		Executed:    executed,
		Calibration: calibration,
	}, nil
}

type GoldenRejected struct {
	ID     string `json:"id"`
	Reason string `json:"reason"`
	Record string `json:"record"`
}

type Golden struct {
	Contract    string            `json:"contract"`
	Model       string            `json:"model"`
	Genesis     string            `json:"genesis"`
	GenesisHash string            `json:"genesis_hash"`
	Manifest    string            `json:"manifest"`
	Blocks      []GoldenBlock     `json:"blocks"`
	Rejected    []GoldenRejected  `json:"rejected_as_block_1"`
	FinalBasis  int               `json:"final_basis"`
	Tip         string            `json:"tip"`
	StateRoots  map[string]string `json:"state_roots"`
}

// Expected first failing rule is independent of the fixture's prose.
// A changed fixture reason cannot authorize a different rejection.

var expectedRejectionRules = map[string]string{
	"wrong-successor":      ruleSuccessor,
	"wrong-successor-root": ruleSuccessorRoot,
	"false-verdict":        ruleVerdict,
	"false-tv":             ruleStatistics,
	"false-neutral-shots":  ruleStatistics,
	"wrong-parent":         ruleParent,
	"wrong-height":         ruleParent,
	"wrong-input":          ruleInput,
	"wrong-denominator":    ruleDenominator,
	"one-count-moved":      ruleStatistics,
}

func compareBlock(r Record, b GoldenBlock) error {
	if r.Hash.String() != b.Hash {
		return fmt.Errorf(
			"block hash mismatch: got %s, expected %s",
			r.Hash,
			b.Hash,
		)
	}

	if r.Height != b.Height {
		return fmt.Errorf("fixture height mismatch")
	}

	if r.InputBasis != b.InputBasis {
		return fmt.Errorf("fixture input basis mismatch")
	}

	if r.SuccessorBasis != b.SuccessorBasis {
		return fmt.Errorf("fixture successor basis mismatch")
	}

	if r.NeutralShots != b.NeutralShots {
		return fmt.Errorf("fixture neutral shots mismatch")
	}

	if r.TVNumerator != b.TVNumerator {
		return fmt.Errorf("fixture TV numerator mismatch")
	}

	if len(b.Counts) != len(r.Counts) {
		return fmt.Errorf("fixture count array length mismatch")
	}

	for i, count := range r.Counts {
		if count != b.Counts[i] {
			return fmt.Errorf("fixture count mismatch at basis %d", i)
		}
	}

	return nil
}

func verifyGolden(path string) error {
	if err := hashSelfTest(); err != nil {
		return err
	}

	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}

	var fixture Golden

	if err := json.Unmarshal(data, &fixture); err != nil {
		return fmt.Errorf("invalid fixture JSON: %w", err)
	}

	if fixture.Contract != "CONTRACT_QuantumBlock_v0.1" {
		return fmt.Errorf("unexpected fixture contract")
	}

	if len(fixture.Blocks) != 6 {
		return fmt.Errorf("expected exactly six accepted blocks")
	}

	if len(fixture.Rejected) != len(expectedRejectionRules) {
		return fmt.Errorf("unexpected number of rejected records")
	}

	modelData, err := decodeHex(fixture.Model)
	if err != nil {
		return err
	}

	if !bytes.Equal(modelData, modelBytes()) {
		return fmt.Errorf("model bytes mismatch")
	}

	genesisData, err := decodeHex(fixture.Genesis)
	if err != nil {
		return err
	}

	g, err := parseGenesis(genesisData)
	if err != nil {
		return err
	}

	if g.Hash.String() != fixture.GenesisHash {
		return fmt.Errorf(
			"genesis hash mismatch: got %s, expected %s",
			g.Hash,
			fixture.GenesisHash,
		)
	}

	manifestData, err := decodeHex(fixture.Manifest)
	if err != nil {
		return err
	}

	m, err := parseManifest(manifestData)
	if err != nil {
		return err
	}

	weights, err := buildReferenceTable()
	if err != nil {
		return err
	}

	chain, err := startChain(g, m, weights)
	if err != nil {
		return err
	}

	// Check all recorded neutral state roots, not just the
	// states visited by this particular six-block chain.

	if len(fixture.StateRoots) != len(neutral) {
		return fmt.Errorf("unexpected state root table length")
	}

	for _, b := range neutral {
		root, err := stateRoot(g.Region, b)
		if err != nil {
			return err
		}

		want, exists := fixture.StateRoots[strconv.Itoa(b)]

		if !exists || root.String() != want {
			return fmt.Errorf(
				"state root mismatch at basis %d: got %s, expected %s",
				b,
				root,
				want,
			)
		}
	}

	for i, b := range fixture.Blocks {
		recordData, err := decodeHex(b.Record)

		if err != nil {
			return fmt.Errorf("block %d: %w", i+1, err)
		}

		side, err := b.sidecars()

		if err != nil {
			return fmt.Errorf("block %d sidecars: %w", i+1, err)
		}

		r, err := chain.advance(recordData, side)

		if err != nil {
			return fmt.Errorf("block %d: %w", i+1, err)
		}

		if err := compareBlock(r, b); err != nil {
			return fmt.Errorf("block %d: %w", i+1, err)
		}

		fmt.Printf(
			"%d %d %d %s\n",
			r.Height,
			r.InputBasis,
			r.SuccessorBasis,
			r.Hash,
		)
	}

	if chain.Height != uint64(len(fixture.Blocks)) {
		return fmt.Errorf("final height mismatch")
	}

	if chain.Basis != fixture.FinalBasis {
		return fmt.Errorf("final basis mismatch")
	}

	if chain.Tip.String() != fixture.Tip {
		return fmt.Errorf("final tip mismatch")
	}

	finalRoot, err := chain.root()
	if err != nil {
		return err
	}

	if finalRoot.String() !=
		fixture.StateRoots[strconv.Itoa(fixture.FinalBasis)] {
		return fmt.Errorf("final state root mismatch")
	}

	// Negative vectors are all candidate replacements for block 1.
	// They share block 1's sidecars and must start from genesis,
	// not from the six-block final chain.

	firstSidecars, err := fixture.Blocks[0].sidecars()

	if err != nil {
		return err
	}

	seen := make(map[string]bool)

	for _, negative := range fixture.Rejected {
		wantRule, exists := expectedRejectionRules[negative.ID]

		if !exists {
			return fmt.Errorf(
				"unknown rejected fixture id %q",
				negative.ID,
			)
		}

		if seen[negative.ID] {
			return fmt.Errorf(
				"duplicate rejected fixture id %q",
				negative.ID,
			)
		}

		seen[negative.ID] = true

		initial, err := startChain(g, m, weights)

		if err != nil {
			return err
		}

		recordData, err := decodeHex(negative.Record)

		if err != nil {
			return fmt.Errorf("%s: %w", negative.ID, err)
		}

		_, err = initial.advance(
			recordData,
			firstSidecars,
		)

		if err == nil {
			return fmt.Errorf(
				"%s: invalid record was accepted",
				negative.ID,
			)
		}

		rejection, ok := err.(*Rejection)

		if !ok {
			return fmt.Errorf(
				"%s: unexpected internal error: %w",
				negative.ID,
				err,
			)
		}

		if rejection.Rule != wantRule {
			return fmt.Errorf(
				"%s: first rejection rule %q, expected %q",
				negative.ID,
				rejection.Rule,
				wantRule,
			)
		}

		if rejection.Reason != negative.Reason {
			return fmt.Errorf(
				"%s: rejection reason %q, expected %q",
				negative.ID,
				rejection.Reason,
				negative.Reason,
			)
		}

		if initial.Height != 0 ||
			initial.Basis != vacuum ||
			initial.Tip != g.Hash ||
			len(initial.Used) != 0 {
			return fmt.Errorf(
				"%s: rejection mutated chain state",
				negative.ID,
			)
		}

		fmt.Printf(
			"%s REJECTED %s\n",
			negative.ID,
			rejection.Rule,
		)
	}

	for id := range expectedRejectionRules {
		if !seen[id] {
			return fmt.Errorf("missing rejected fixture %q", id)
		}
	}

	return nil
}

func main() {
	if len(os.Args) != 3 || os.Args[1] != "verify" {
		fmt.Fprintln(
			os.Stderr,
			"usage: qblock verify <golden.json>",
		)

		os.Exit(1)
	}

	if err := verifyGolden(os.Args[2]); err != nil {
		message := strings.TrimSpace(err.Error())

		fmt.Fprintln(
			os.Stderr,
			"qblock:",
			message,
		)

		os.Exit(1)
	}
}
