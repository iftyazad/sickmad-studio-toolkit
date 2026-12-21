---
name: audit-video-export
description: Check a finished video file against its delivery spec with FFprobe and a short visual review. Use when verifying dimensions, rotation, frame rate, frame count, duration, or audio before handing over an export.
---

# Audit a video export

1. Confirm the target width, height, frame rate, frame count and audio requirement. Use the editor's exact rational frame rate when available. Locate the final render and check that FFprobe is installed.
2. Run the [local checker](scripts/audit_export.py) with the intended spec. The example is a 12-second silent vertical export.

   ```sh
   python3 scripts/audit_export.py final.mp4 --width 1080 --height 1920 --fps 30 --frames 360 --audio absent
   ```

3. Read the observed streams and any mismatches. The checker uses the rotation metadata and expects square pixels when the file specifies a pixel aspect ratio. The reported frame rate is the stream's average. Where constant cadence is required, verify the presentation timestamps or the encoder settings as a separate check.
4. Play the actual export. Review the opening, the densest caption, the last frame and the cut across a loop boundary. At normal playback speed, check any obvious duplicate frames, cropping, small text, and whether the audio matches the intended cut.
5. Keep the audit with the exact exported file. If an export is repaired or re-encoded, rerun the check on the replacement.
