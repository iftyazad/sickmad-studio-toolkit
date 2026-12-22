---
name: check-audio-delivery
description: Measure the loudness and true peak of a full video mix and review narration against music and effects. Use before a video handoff, after a loud sound-effects revision, or when a client supplies an audio delivery spec.
---

# Check audio delivery

1. Confirm the distribution spec and the track to review. Record target integrated loudness, allowed deviation, true-peak ceiling, and output version. If the spec is undecided, gather measurements and label them as observations.
2. Measure the full exported program with the [read-only FFmpeg helper](scripts/measure_mix.py). The first audio track is `--track 0`. The figures here describe a fictional delivery brief.

   ```sh
   python3 scripts/measure_mix.py final.mp4 --track 0 --target-lufs -16 --tolerance-lu 1 --max-dbtp -1
   ```

3. Listen on headphones and a phone speaker. Mark the timestamp when an effect obscures a word, a music transition jumps, or a join sounds abrupt. Adjust the relevant cue in the edit. Give dense narration a little space before raising the full mix.
4. Re-export and measure that exact file. Report the stream index, integrated loudness, true peak, and results of the listening pass. The tool reports whole-program measurements, so inspect the individual moments by ear.

The script writes a JSON report to stdout. Exit 1 indicates a silent or
out-of-spec mix. Exit 2 indicates an invalid input or analysis failure.
Without delivery targets it reports measurements for review.
