---
name: check-caption-cues
description: Check a short video's frame-based caption sheet and export SRT. Use when preparing subtitles for a cut, checking overlaps, or handing a review file to an editor.
---

# Check Caption Cues

1. Verify the clip's constant timeline rate and frame count in the editor. Use the actual rational rate, for example `30000/1001`, when the editor identifies it that way. For variable-rate source, work from the conformed edit timeline.
2. Prepare a UTF-8 CSV with `start_frame,end_frame,text`. Count from frame zero. Record the first frame after the cue as the end. Keep quoted line breaks in a single caption field.
3. From the toolkit folder, run `python3 cue_sheet.py cues.csv --fps RATE --frames FRAME_COUNT > review.srt`. Use a fresh output path. Correct any reported record before sending the file.
4. Watch the first cue, a cue near a cut, and the last cue at playback speed. Verify that text breaks read naturally and that the file ends within the intended cut. Hand off the SRT and the timeline rate with the review file.
