# Sickmad Studio Toolkit

I use frame numbers when handing off a short edit. This utility checks a frame
cue sheet and turns it into an SRT file for review.

```sh
python3 cue_sheet.py examples/intake-cues.csv --fps 24000/1001 --frames 240 > intake.srt
```

The CSV takes `start_frame,end_frame,text`. Frame zero is the start of the source
clip. The end frame is the first frame after the caption, so two cues can meet
at the same frame. Use the actual constant timeline rate, including fractions
such as `30000/1001`. Timestamps are calculated from the original frame number
and rounded down to milliseconds. Each cue must fit within the clip.

Sample captions are original text. Copy the
[caption handoff skill](skills/check-caption-cues/SKILL.md) into your own workflow
if you want a repeatable review procedure.

Python 3.10 or later and the standard library are enough. Run
`python3 -m unittest discover -s tests -v` to check timing and invalid inputs.
