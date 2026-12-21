---
name: resume-video-generation
description: Resume paid image, audio, or video generation after a crash, timeout, or handoff. Use when reviewing pending jobs, reconciling credits, or checking the remaining budget before making a new request.
---

# Resume video generation

1. Inspect the local output folder, project notes and the provider's job history. Match each take by job ID and intended shot. Recover completed files and keep the accepted edit intact.
2. Use one ledger per provider account and unit of billing. Record the maximum quoted charge before submission and store the provider's receipt or job ID as soon as it exists. A request with an unknown outcome stays uncertain. Check it against the provider before resubmitting.
3. Update the ledger using confirmed outcomes. A settled job uses the amount actually charged. A void job requires confirmation that no charge applies. Leave submitted and uncertain charges reserved at their quoted amount.
4. Run the [read-only checker](scripts/check_ledger.py). Use `--consider` to check a single draft against remaining headroom. Compare the result to the current provider balance and the user's approved spending. Recheck live terms and get any needed approval before submitting. Prefer an approved take or local render if it solves the edit without a new charge.
5. Hand off the recovered takes, unresolved receipts and the next edit decision. Limit the ledger to job references and billing counts. Keep credentials in the provider's sign-in or secret storage.

See [the ledger format and fictional example](references/ledger.md).
