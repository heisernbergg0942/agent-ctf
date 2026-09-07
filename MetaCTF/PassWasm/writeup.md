# PassWasm

## Category
Reverse (WebAssembly)

## Summary
A Rust→WASM "diary password" validator. The password is `MetaCTF{<20 digits>}`;
the 20 digits must satisfy a chain of arithmetic constraints compiled into
`validate_password`. Recover the digits by decompiling the WASM, carefully
mapping every comparison to the right struct field, and solving the resulting
constraint system.

## Steps

1. **Fetch resources** — the page loads `./pkg/wasm_password_validator.js` +
   `wasm_password_validator_bg.wasm`. Exported symbol: `validate_password(ptr,len)`.

2. **Decompile** — `wasm-decompile wasm_password_validator_bg.wasm`.
   `validate_password` first checks length == 29 and the wrapper
   `MetaCTF{...}` (`a[0..7] == "MetaCTF{"`, `a[28] == '}'`).

3. **Trace the digit checks** — the inner 20 chars are parsed as digits into a
   20-field struct `d` (fields `a..t` = digits 0..19). The validation block
   (`B_oa`) compares struct fields. **Critical pitfall:** the decompiler reuses
   local names, and at the earlier `B_p` block two locals are pre-loaded as
   `f = d.j` (digit 9) and `g = d.r` (digit 17). Reading them as digit 5/6 (the
   obvious guess) produces contradictory equations — reconfirming each operand's
   source is what unblocks it.

4. **Constraints** (digits d0..d19):
   ```
   d9,d17,d5,d15,d19 != 0
   d4+d15==10   d18*d1==2    d15==d9     d15-d1==5
   d5-d17==-1   d17-d0==4    d1*d10==18  d8*d18==5
   d13+d8==14   d9+d8==12    d11*d4==0   d12-d19==1
   d9%d17==7    d16*d14==40  d7-d4==1    d6+d0==6
   d4-d6==1     d2==d16      d0%d5==4    d10%d15==2
   d19+d18==3   d14-d13==-4  d3*d19==12
   ```

5. **Solve** with z3 → digits `42863724579039578812`.

6. **Verify** — run the real module:
   `validate_password("MetaCTF{42863724579039578812}")` → `"You can validate the challenge with this password"`.

## Reproduce
```bash
cd MetaCTF/PassWasm
python3 solve.py     # needs z3-solver
```

## Flag
MetaCTF{42863724579039578812}
