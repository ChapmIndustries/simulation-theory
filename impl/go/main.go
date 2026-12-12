// Fourth implementation of the Simulation Theory core ledger (rulesets 1 and 3).
//
// Written by Grok (xAI) on 2026-12-12 from the written specification alone:
// docs/SPEC_CORE_LEDGER.md, docs/contracts/CONTRACT_LatticeGas_v0.1.md and the three
// golden vector files at commit 1e86054, without reading any project source code.
// Standard library only; BLAKE2b is Grok's own, from RFC 7693.
//
// Changes made by Claude after testing: gofmt, this header, and one correction in
// blake2bState.Write (marked there). The as-received text is the previous commit.
// This program generates chains for valid command lines; it does not implement the
// input rejection of spec section 10 or a validator (see impl/go/README.md).
package main

import (
	"encoding/binary"
	"encoding/hex"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

// ==================== BLAKE2b ====================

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
	// Corrected by Claude after differential testing (see impl/go/README.md): a full
	// buffer is compressed only once more input arrives, so that a message whose
	// length is a non-zero multiple of 128 bytes ends in a block with the final flag
	// set (RFC 7693 section 3.3). As received, such a message got an extra all-zero
	// final block and a wrong digest (e.g. the obstacle list of 8, 16, 24... cells).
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

func Hnn(nn int, person string, data []byte) []byte {
	st := newBlake2b(nn, []byte(person))
	st.Write(data)
	return st.Sum()
}

// ==================== Ledger ====================

var dirs = [6][2]int64{{1, 0}, {0, 1}, {-1, 1}, {-1, 0}, {0, -1}, {1, -1}}

// Collision table: for fluid low 6 bits, [b=0, b=1]
var collideTable [64][2]byte

func init() {
	// From CONTRACT table
	tableStr := `
0x00 -> 0x00, 0x00
0x01 -> 0x01, 0x01
0x02 -> 0x02, 0x02
0x03 -> 0x03, 0x03
0x04 -> 0x04, 0x04
0x05 -> 0x05, 0x05
0x06 -> 0x06, 0x06
0x07 -> 0x07, 0x07
0x08 -> 0x08, 0x08
0x09 -> 0x24, 0x12
0x0A -> 0x0A, 0x0A
0x0B -> 0x0B, 0x0B
0x0C -> 0x0C, 0x0C
0x0D -> 0x0D, 0x0D
0x0E -> 0x0E, 0x0E
0x0F -> 0x0F, 0x0F
0x10 -> 0x10, 0x10
0x11 -> 0x11, 0x11
0x12 -> 0x09, 0x24
0x13 -> 0x13, 0x13
0x14 -> 0x14, 0x14
0x15 -> 0x2A, 0x2A
0x16 -> 0x16, 0x16
0x17 -> 0x17, 0x17
0x18 -> 0x18, 0x18
0x19 -> 0x19, 0x19
0x1A -> 0x1A, 0x1A
0x1B -> 0x1B, 0x1B
0x1C -> 0x1C, 0x1C
0x1D -> 0x1D, 0x1D
0x1E -> 0x1E, 0x1E
0x1F -> 0x1F, 0x1F
0x20 -> 0x20, 0x20
0x21 -> 0x21, 0x21
0x22 -> 0x22, 0x22
0x23 -> 0x23, 0x23
0x24 -> 0x12, 0x09
0x25 -> 0x25, 0x25
0x26 -> 0x26, 0x26
0x27 -> 0x27, 0x27
0x28 -> 0x28, 0x28
0x29 -> 0x29, 0x29
0x2A -> 0x15, 0x15
0x2B -> 0x2B, 0x2B
0x2C -> 0x2C, 0x2C
0x2D -> 0x2D, 0x2D
0x2E -> 0x2E, 0x2E
0x2F -> 0x2F, 0x2F
0x30 -> 0x30, 0x30
0x31 -> 0x31, 0x31
0x32 -> 0x32, 0x32
0x33 -> 0x33, 0x33
0x34 -> 0x34, 0x34
0x35 -> 0x35, 0x35
0x36 -> 0x36, 0x36
0x37 -> 0x37, 0x37
0x38 -> 0x38, 0x38
0x39 -> 0x39, 0x39
0x3A -> 0x3A, 0x3A
0x3B -> 0x3B, 0x3B
0x3C -> 0x3C, 0x3C
0x3D -> 0x3D, 0x3D
0x3E -> 0x3E, 0x3E
0x3F -> 0x3F, 0x3F
`
	for _, line := range strings.Split(tableStr, "\n") {
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		parts := strings.Split(line, " -> ")
		in, _ := strconv.ParseUint(parts[0], 0, 8)
		outs := strings.Split(parts[1], ", ")
		o0, _ := strconv.ParseUint(outs[0], 0, 8)
		o1, _ := strconv.ParseUint(outs[1], 0, 8)
		collideTable[in] = [2]byte{byte(o0), byte(o1)}
	}
}

type Point struct{ q, r int64 }

func putU32(b []byte, v uint32) {
	binary.LittleEndian.PutUint32(b, v)
}
func putU64(b []byte, v uint64) {
	binary.LittleEndian.PutUint64(b, v)
}
func putI64(b []byte, v int64) {
	binary.LittleEndian.PutUint64(b, uint64(v))
}

func stateRoot(state []byte, W, Hgt uint32) []byte {
	n := int(W * Hgt)
	leaves := make([][]byte, n)
	idx := 0
	for r := uint32(0); r < Hgt; r++ {
		for q := uint32(0); q < W; q++ {
			buf := make([]byte, 8+8+1)
			putI64(buf[0:8], int64(q))
			putI64(buf[8:16], int64(r))
			buf[16] = state[idx]
			leaves[idx] = H("st-leaf", buf)
			idx++
		}
	}
	for len(leaves) > 1 {
		next := make([][]byte, 0, (len(leaves)+1)/2)
		for i := 0; i < len(leaves); i += 2 {
			if i+1 == len(leaves) {
				next = append(next, leaves[i])
			} else {
				buf := append(leaves[i], leaves[i+1]...)
				next = append(next, H("st-node", buf))
			}
		}
		leaves = next
	}
	buf := make([]byte, 4+4+32)
	putU32(buf[0:4], W)
	putU32(buf[4:8], Hgt)
	copy(buf[8:], leaves[0])
	return H("st-root", buf)
}

func computeTotals(state []byte, W, Hgt uint32) (mass uint64, me1, me2 int64) {
	idx := 0
	for r := uint32(0); r < Hgt; r++ {
		for q := uint32(0); q < W; q++ {
			s := state[idx]
			for i := 0; i < 6; i++ {
				if s&(1<<i) != 0 {
					mass++
					me1 += dirs[i][0]
					me2 += dirs[i][1]
				}
			}
			idx++
		}
	}
	return
}

func bounce(s byte) byte {
	obs := s & 0x40
	var ns byte
	for i := 0; i < 6; i++ {
		if s&(1<<i) != 0 {
			ns |= 1 << ((i + 3) % 6)
		}
	}
	return ns | obs
}

func cellMom(s byte) (m1, m2 int64) {
	for i := 0; i < 6; i++ {
		if s&(1<<i) != 0 {
			m1 += dirs[i][0]
			m2 += dirs[i][1]
		}
	}
	return
}

func tieBit(seed []byte, t uint64, q, r int64) byte {
	buf := make([]byte, 32+8+8+8)
	copy(buf[0:32], seed)
	putU64(buf[32:40], t)
	putI64(buf[40:48], q)
	putI64(buf[48:56], r)
	h := H("st-rand", buf)
	return h[0] & 1
}

func forceDraw(key uint64, t uint64, q, r int64) uint64 {
	z := mix(key ^ (t * 0x9E3779B97F4A7C15))
	z = mix(z ^ (uint64(q) * 0xBF58476D1CE4E5B9))
	z = mix(z ^ (uint64(r) * 0x94D049BB133111EB))
	return z >> 32
}

func mix(z uint64) uint64 {
	z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9
	z = (z ^ (z >> 27)) * 0x94D049BB133111EB
	return z ^ (z >> 31)
}

func forceKey(seed []byte) uint64 {
	d := Hnn(8, "st-forcekey", seed)
	return binary.LittleEndian.Uint64(d)
}

func nextState(state []byte, W, Hgt uint32, seed []byte, t uint64, ruleset uint32, k byte, threshold uint64, key uint64) (newState []byte, dImp1, dImp2 int64, dfirings uint64, dfimp1, dfimp2 int64) {
	n := int(W * Hgt)
	post := make([]byte, n)
	idx := 0
	for rr := uint32(0); rr < Hgt; rr++ {
		for qq := uint32(0); qq < W; qq++ {
			s := state[idx]
			if s&0x40 != 0 {
				// obstacle bounce
				before1, before2 := cellMom(s)
				ps := bounce(s)
				post[idx] = ps
				after1, after2 := cellMom(ps)
				dImp1 += before1 - after1
				dImp2 += before2 - after2
			} else {
				// fluid
				b := tieBit(seed, t, int64(qq), int64(rr))
				low := s & 0x3f
				post[idx] = collideTable[low][b]
			}
			idx++
		}
	}
	// stream
	newState = make([]byte, n)
	idx = 0
	for rr := uint32(0); rr < Hgt; rr++ {
		for qq := uint32(0); qq < W; qq++ {
			var ns byte
			obs := state[idx] & 0x40 // own obstacle flag
			for i := 0; i < 6; i++ {
				sq := int64(qq) - dirs[i][0]
				sr := int64(rr) - dirs[i][1]
				// wrap
				sq = ((sq % int64(W)) + int64(W)) % int64(W)
				sr = ((sr % int64(Hgt)) + int64(Hgt)) % int64(Hgt)
				sidx := int(sr)*int(W) + int(sq)
				if post[sidx]&(1<<i) != 0 {
					ns |= 1 << i
				}
			}
			newState[idx] = ns | obs
			idx++
		}
	}
	if ruleset == 3 {
		idx = 0
		for rr := uint32(0); rr < Hgt; rr++ {
			for qq := uint32(0); qq < W; qq++ {
				s := newState[idx]
				if s&0x40 == 0 { // fluid
					opp := (k + 3) % 6
					if s&(1<<opp) != 0 && s&(1<<k) == 0 {
						if forceDraw(key, t, int64(qq), int64(rr)) < threshold {
							// fire
							s &^= 1 << opp
							s |= 1 << k
							newState[idx] = s
							dfirings++
							dfimp1 += 2 * dirs[k][0]
							dfimp2 += 2 * dirs[k][1]
						}
					}
				}
				idx++
			}
		}
	}
	return
}

func genesis(seed []byte, W, Hgt uint32, a, d uint32, obstacles []Point) (state []byte, params []byte) {
	n := int(W * Hgt)
	state = make([]byte, n)
	obsSet := make(map[Point]bool)
	for _, p := range obstacles {
		if p.q < 0 || p.q >= int64(W) || p.r < 0 || p.r >= int64(Hgt) {
			fmt.Fprintln(os.Stderr, "obstacle outside")
			os.Exit(1)
		}
		obsSet[p] = true
	}
	idx := 0
	for r := uint32(0); r < Hgt; r++ {
		for q := uint32(0); q < W; q++ {
			p := Point{int64(q), int64(r)}
			if obsSet[p] {
				state[idx] = 0x40
			} else {
				var s byte
				for i := 0; i < 6; i++ {
					buf := make([]byte, 32+8+8+1)
					copy(buf[0:32], seed)
					putI64(buf[32:40], int64(q))
					putI64(buf[40:48], int64(r))
					buf[48] = byte(i)
					h := H("st-genesis", buf)
					u := binary.LittleEndian.Uint64(h[0:8])
					if u%uint64(d) < uint64(a) {
						s |= 1 << i
					}
				}
				state[idx] = s
			}
			idx++
		}
	}
	// params
	obsList := make([]Point, 0, len(obsSet))
	for p := range obsSet {
		obsList = append(obsList, p)
	}
	sort.Slice(obsList, func(i, j int) bool {
		if obsList[i].q != obsList[j].q {
			return obsList[i].q < obsList[j].q
		}
		return obsList[i].r < obsList[j].r
	})
	obsBuf := make([]byte, 0, 16*len(obsList))
	for _, p := range obsList {
		b := make([]byte, 16)
		putI64(b[0:8], p.q)
		putI64(b[8:16], p.r)
		obsBuf = append(obsBuf, b...)
	}
	obsHash := H("st-obstacles", obsBuf)
	parBuf := make([]byte, 32+4+4+4+4+32)
	copy(parBuf[0:32], seed)
	putU32(parBuf[32:36], W)
	putU32(parBuf[36:40], Hgt)
	putU32(parBuf[40:44], a)
	putU32(parBuf[44:48], d)
	copy(parBuf[48:], obsHash)
	params = H("st-genesis-par", parBuf)
	return
}

func blockHash(parent []byte, height uint64, ruleset uint32, sroot []byte, mass uint64, m1, m2, oi1, oi2 int64, producer []byte, k byte, thresh, firings uint64, fi1, fi2 int64) []byte {
	var buf []byte
	buf = append(buf, parent...)
	b := make([]byte, 8)
	putU64(b, height)
	buf = append(buf, b...)
	b = make([]byte, 4)
	putU32(b, ruleset)
	buf = append(buf, b...)
	buf = append(buf, sroot...)
	b = make([]byte, 8)
	putU64(b, mass)
	buf = append(buf, b...)
	b = make([]byte, 8)
	putI64(b, m1)
	buf = append(buf, b...)
	b = make([]byte, 8)
	putI64(b, m2)
	buf = append(buf, b...)
	b = make([]byte, 8)
	putI64(b, oi1)
	buf = append(buf, b...)
	b = make([]byte, 8)
	putI64(b, oi2)
	buf = append(buf, b...)
	buf = append(buf, producer...)
	if ruleset == 3 {
		buf = append(buf, k)
		b = make([]byte, 8)
		putU64(b, thresh)
		buf = append(buf, b...)
		b = make([]byte, 8)
		putU64(b, firings)
		buf = append(buf, b...)
		b = make([]byte, 8)
		putI64(b, fi1)
		buf = append(buf, b...)
		b = make([]byte, 8)
		putI64(b, fi2)
		buf = append(buf, b...)
	}
	return H("st-block", buf)
}

func main() {
	args := os.Args[1:]
	if len(args) == 0 {
		fmt.Fprintln(os.Stderr, "usage")
		os.Exit(1)
	}
	forced := false
	var k byte
	var threshold uint64
	if args[0] == "--forced" {
		forced = true
		if len(args) < 8 {
			fmt.Fprintln(os.Stderr, "usage: ledger --forced K THRESHOLD SEED_HEX W H A D TICKS [OBSTACLES]")
			os.Exit(1)
		}
		kk, _ := strconv.ParseUint(args[1], 10, 8)
		k = byte(kk)
		threshold, _ = strconv.ParseUint(args[2], 10, 64)
		args = args[3:]
	}
	if len(args) < 6 {
		fmt.Fprintln(os.Stderr, "usage: ledger SEED_HEX W H A D TICKS [OBSTACLES]")
		os.Exit(1)
	}
	seedHex := args[0]
	if len(seedHex) != 64 {
		fmt.Fprintln(os.Stderr, "seed must be 64 hex")
		os.Exit(1)
	}
	seed, err := hex.DecodeString(seedHex)
	if err != nil {
		fmt.Fprintln(os.Stderr, "bad seed")
		os.Exit(1)
	}
	W64, _ := strconv.ParseUint(args[1], 10, 32)
	H64, _ := strconv.ParseUint(args[2], 10, 32)
	a64, _ := strconv.ParseUint(args[3], 10, 32)
	d64, _ := strconv.ParseUint(args[4], 10, 32)
	ticks64, _ := strconv.ParseUint(args[5], 10, 64)
	W, Hgt, a, d := uint32(W64), uint32(H64), uint32(a64), uint32(d64)
	ticks := int(ticks64)
	var obstacles []Point
	if len(args) > 6 {
		obsStr := args[6]
		if obsStr != "" {
			parts := strings.Split(obsStr, ";")
			for _, p := range parts {
				if p == "" {
					continue
				}
				qr := strings.Split(p, ",")
				if len(qr) != 2 {
					fmt.Fprintln(os.Stderr, "bad obstacle")
					os.Exit(1)
				}
				qq, _ := strconv.ParseInt(qr[0], 10, 64)
				rr, _ := strconv.ParseInt(qr[1], 10, 64)
				obstacles = append(obstacles, Point{qq, rr})
			}
		}
	}
	ruleset := uint32(1)
	if forced {
		ruleset = 3
	}
	// genesis
	state, params := genesis(seed, W, Hgt, a, d, obstacles)
	var parent []byte
	if forced {
		frcBuf := make([]byte, 32+1+8)
		copy(frcBuf[0:32], params)
		frcBuf[32] = k
		putU64(frcBuf[33:41], threshold)
		parent = H("st-genesis-frc", frcBuf)
	} else {
		parent = params
	}
	producer := make([]byte, 32) // zeros
	mass, m1, m2 := computeTotals(state, W, Hgt)
	var oi1, oi2 int64
	var firings uint64
	var fi1, fi2 int64
	sroot := stateRoot(state, W, Hgt)
	bh := blockHash(parent, 0, ruleset, sroot, mass, m1, m2, oi1, oi2, producer, k, threshold, firings, fi1, fi2)
	// print genesis
	printLine(0, bh, sroot, mass, m1, m2, oi1, oi2, ruleset, firings, fi1, fi2)
	fkey := uint64(0)
	if forced {
		fkey = forceKey(seed)
	}
	for n := 1; n <= ticks; n++ {
		t := uint64(n - 1)
		ns, di1, di2, df, dfi1, dfi2 := nextState(state, W, Hgt, seed, t, ruleset, k, threshold, fkey)
		state = ns
		oi1 += di1
		oi2 += di2
		firings += df
		fi1 += dfi1
		fi2 += dfi2
		mass, m1, m2 = computeTotals(state, W, Hgt)
		sroot = stateRoot(state, W, Hgt)
		bh = blockHash(bh, uint64(n), ruleset, sroot, mass, m1, m2, oi1, oi2, producer, k, threshold, firings, fi1, fi2)
		printLine(uint64(n), bh, sroot, mass, m1, m2, oi1, oi2, ruleset, firings, fi1, fi2)
	}
}

func printLine(h uint64, bh, sr []byte, mass uint64, m1, m2, oi1, oi2 int64, ruleset uint32, fir uint64, fi1, fi2 int64) {
	fmt.Printf("%d %s %s %d %d %d %d %d", h, hex.EncodeToString(bh), hex.EncodeToString(sr), mass, m1, m2, oi1, oi2)
	if ruleset == 3 {
		fmt.Printf(" %d %d %d", fir, fi1, fi2)
	}
	fmt.Println()
}
