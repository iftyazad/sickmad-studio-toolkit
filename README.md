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

## Claude Code video skills

Open this repository in Claude Code, then invoke a skill by name. To use one in
another project, copy its entire folder from `.claude/skills/` to the same
location in that project. Keep the scripts, examples and references with it.
[Claude Code skills documentation](https://code.claude.com/docs/en/skills)

| Skill | What it helps you finish |
| --- | --- |
| [`/plan-short-video`](.claude/skills/plan-short-video/SKILL.md) | A frame-based shot plan, a silent-playback review and a list of decisions to approve before production. |
| [`/audit-video-export`](.claude/skills/audit-video-export/SKILL.md) | A local FFprobe report on dimensions, frame count, average frame rate and audio, followed by a playback check. |
| [`/resume-video-generation`](.claude/skills/resume-video-generation/SKILL.md) | A review of completed takes, unresolved provider jobs and budget headroom before another request. |
| [`/audit-explainer-evidence`](.claude/skills/audit-explainer-evidence/SKILL.md) | A dated claim register with source-origin and freshness checks. |
| [`/check-audio-delivery`](.claude/skills/check-audio-delivery/SKILL.md) | An FFmpeg report on integrated loudness and true peak, followed by a listening pass. |

The examples are fictional. Python 3.10+ runs the helper scripts.
The export auditor requires FFprobe. The audio checker and integration tests use FFmpeg.

Run `python3 -m unittest discover -s tests -v` to check the caption tool and skill helpers.
