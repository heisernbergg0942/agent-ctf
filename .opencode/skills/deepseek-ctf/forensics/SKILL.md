---
name: deepseek-ctf-forensics
description: Forensics and steganography with DeepSeek V4 Pro pattern analysis
---

# Forensics — DeepSeek Optimized

DeepSeek V4 Pro's 1M context is useful for feeding entire file contents, memory
dumps, or large artifacts. Use single commands that capture maximum information.

## File Analysis Checklist

### Step 1: Identify file type

```bash
file ./unknown_file | tee ./artifacts/file_info.txt
```

### Step 2: Embedded files/signatures

```bash
binwalk ./unknown_file | tee ./artifacts/binwalk.txt
```

### Step 3: Readable strings

```bash
strings -n 8 ./unknown_file | tee ./artifacts/strings.txt
strings -e l ./unknown_file | grep -i flag | tee ./artifacts/utf16_flag.txt
```

### Step 4: Metadata

```bash
exiftool ./unknown_file | tee ./artifacts/exif.txt
```

## Steganography Patterns

| Format | Tool | Command |
|--------|------|---------|
| JPEG | steghide | `steghide extract -sf image.jpg` (try empty password) |
| PNG | zsteg | `zsteg image.png` |
| PNG/JPG | custom LSB | Python PIL script |
| Audio | spectrogram | `sox audio.wav -n spectrogram -o spectrogram.png` |

## Memory Dumps

```bash
volatility3 -f ./dump.dmp windows.info | tee ./artifacts/vol_info.txt
strings -e l ./dump.dmp | grep -i flag | tee ./artifacts/dump_flags.txt
```

## YAFFS2 Images

Do **not** use `modprobe yaffs` on modern kernels. Use userspace tools:

```bash
unyaffs ./image.yaffs ./output_dir/
# OR
yaffshiv -r ./image.yaffs
```

## Key Rule

For forensics: **capture artifacts first, analyze second**. DeepSeek is best at
pattern recognition once the data is in front of it. Use `tee` to save every
command output.
