# Hiding Deep Within

## Category
Forensics

## Summary
The PowerPoint file is an OOXML ZIP archive. The prank image is not placed in
the usual slide media relationship path; it is stored directly as
`ppt/flag.png`. Extracting that member reveals a PNG containing the flag text.

## Steps
1. List the PowerPoint ZIP members:
   ```bash
   unzip -l HighestQualityMemeTemplates.pptx
   ```
2. Notice `ppt/flag.png` among normal `ppt/media/image*.{png,jpeg}` files.
3. Extract it:
   ```bash
   unzip -p HighestQualityMemeTemplates.pptx ppt/flag.png > extracted/flag.png
   ```
4. Open `extracted/flag.png` and read the flag.

## Evidence
Package listing shows the hidden image is stored outside the normal slide media
set:

```text
ppt/flag.png
ppt/media/image1.jpeg
ppt/media/image10.jpeg
...
```

Extracted proof image:

```text
extracted/flag.png
```

Human-readable cropped evidence for the writeup:

```text
proof/flag-visible.png
```

## Reproduce
```bash
python3 MetaCTF/Hiding\ Deep\ Within/solve.py
```

## Flag
MetaCTF{Oh_b01_y0uv3_f0und_m33333}
