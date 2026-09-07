package main

import (
	"crypto/sha256"
	"encoding/binary"
	"fmt"
	"math/rand"
	"sync"
	"sync/atomic"
)

// target = the value published by the challenge (first HashWidth bytes of
// SHA-256, big-endian, as a uint32). Replace with your real target.
const target = 0x1e865150

const hashWidth = 4 // must match HashWidth in password_check.go

const alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" +
	"!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}"

// passLen must satisfy len(alphabet)^passLen >> 2^(8*hashWidth), otherwise
// you risk exhausting the space before finding a match. At 94 chars and
// passLen=10 the space is ~5.4e19 vs. an expected ~4.3e9 tries for a
// 4-byte target — comfortably oversized, so random sampling (not
// exhaustive lexicographic enumeration) is the right strategy here.
const passLen = 10

func randomCandidate(rng *rand.Rand) string {
	b := make([]byte, passLen)
	for i := range b {
		b[i] = alphabet[rng.Intn(len(alphabet))]
	}
	return string(b)
}

func matches(candidate string) bool {
	sum := sha256.Sum256([]byte(candidate))
	return binary.BigEndian.Uint32(sum[:hashWidth]) == target
}

func worker(id int, found *int32, tries *uint64, wg *sync.WaitGroup) {
	defer wg.Done()
	rng := rand.New(rand.NewSource(int64(id) + 1))
	for atomic.LoadInt32(found) == 0 {
		c := randomCandidate(rng)
		atomic.AddUint64(tries, 1)
		if matches(c) {
			if atomic.CompareAndSwapInt32(found, 0, 1) {
				fmt.Println("Collision found:", c)
			}
			return
		}
	}
}

func main() {
	numWorkers := 8
	var found int32
	var tries uint64
	var wg sync.WaitGroup

	for i := 0; i < numWorkers; i++ {
		wg.Add(1)
		go worker(i, &found, &tries, &wg)
	}
	wg.Wait()
	fmt.Println("Total attempts:", tries)
}
