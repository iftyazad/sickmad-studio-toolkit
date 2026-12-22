---
name: audit-explainer-evidence
description: Review factual narration and on-screen claims against a dated evidence register. Use for a documentary, a current-events explainer, or a mixed footage and graphics edit that needs attribution and a freshness check.
---

# Audit explainer evidence

1. Break the script into checkable claims and tag the line or time range where each appears. Keep a narrow service or event claim narrow. Verify a cause, an outcome, and an estimate separately when they appear in the same sentence.
2. Record each source's URL, original publisher, reporting origin and the time you checked it. Open the original notice or document. Read the passage in context. Two articles repeating one notice share an origin. Track facts, attributed statements, inference and illustration as separate kinds.
3. For facts that move quickly, set a recheck window. Use a time zone in every timestamp. Update stale claims before the voice and graphic lock, then run the check again on the final edit.

   ```sh
   python3 scripts/check_evidence.py examples/repair-workshop.json --as-of 2025-07-01T15:00:00Z
   ```

4. Read the report, then check the evidence itself. Review the wording of each caption and source strip against the cited passage. Label inferences and illustrative images clearly. A script passing the structural check still goes through editorial review.
5. Preserve the final register with the edit. Share links you can publish and keep any private source material in approved storage.

Use the [example register](examples/repair-workshop.json) and [format notes](references/register.md).
