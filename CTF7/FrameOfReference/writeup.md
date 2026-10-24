# Frame of Reference

## Category

OSINT / EXIF metadata

## Summary

The report requires both an incident-window timestamp and the north loading
dock coordinates. `cam_north_dock.jpg` is the only image satisfying both:
`2024-03-14 14:06:22`, at 41.8901 N, -87.6234 W. Its EXIF User Comment is a
Base64-encoded flag.

## Decoys

- `cam_north_dock_earlier.jpg`: correct location, but 11:47:03 is outside the
  14:02–14:10 window.
- `cam_south_gate.jpg`: correct time, but different coordinates.

## Reproduce

```bash
python3 CTF7/FrameOfReference/solve.py
```

## Flag

CREST{ex1f_t1m3st4mps_d0nt_l13_but_p30pl3_d0}
