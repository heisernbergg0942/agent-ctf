---
name: ctf-crypto-ctr-keystream-reuse
description: Use when ciphertexts reuse a stream-cipher keystream.
---
# CTR/Stream Keystream Reuse

Proven on: CNCC Apsara PhotoBomb.

## Attack
If the same key+nonce (CTR counter state / stream) is reused across files,
XORing two ciphertexts cancels the keystream and yields the XOR of the two
plaintexts:

```python
c12 = bytes(a ^ b for a, b in zip(open('roll_01.enc','rb').read(),
                                  open('roll_03.enc','rb').read()))
# reshape to the SECOND file's dimensions to view the XOR visually
```
For RGB images the XOR recovers a visual XOR of the two frames; the real flag
is often hidden in a channel/footer. Read the LSB of a color channel in the
footer region to complete the flag body.

## When to suspect
- Multiple ciphertext blobs described as “encrypted frames/pictures” sharing a
  nonce or key hint.
- Blobs of identical length (same dimensions) that are all-or-nothing random.

## Pitfall
- Two files may have DIFFERENT dimensions; reshape the XOR result using the
  SECOND file's width/height before viewing.
- The flag may be split across multiple XOR pairs, each yielding a chunk.
