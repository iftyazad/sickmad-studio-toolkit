"""Review charges and unresolved requests without submitting any new work."""

import argparse
import json
from pathlib import Path
import sys


STATES = {"draft", "submitted", "uncertain", "settled", "void"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field in ledger object")
        result[key] = value
    return result


def units(raw, field):
    if type(raw) is not int or raw < 0:
        raise ValueError(f"{field} must be a nonnegative integer")
    return raw


def label(value, field):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{field} must be nonempty text with no surrounding whitespace")
    return value


def summarize(ledger, consider):
    budget = units(ledger["budget_units"], "budget_units")
    jobs = ledger["jobs"]
    if not isinstance(jobs, list):
        raise ValueError("jobs must be a list")
    seen, provider_ids, drafts = set(), set(), {}
    unclear = []
    reserved = spent = 0
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError("each job must be an object")
        key = label(job.get("id"), "job id")
        if key in seen:
            raise ValueError("duplicate local job id")
        seen.add(key)
        state = label(job.get("state"), "state")
        if state not in STATES:
            raise ValueError("unrecognized job state")
        quote = units(job.get("quoted_units"), "quoted_units")
        if "provider_job_id" in job:
            provider = label(job["provider_job_id"], "provider_job_id")
            if provider in provider_ids:
                raise ValueError("provider job id assigned to more than one take")
            provider_ids.add(provider)
        elif state == "submitted":
            raise ValueError("submitted job needs a provider job id")
        if state == "settled":
            spent += units(job.get("charged_units"), "charged_units")
        elif "charged_units" in job:
            raise ValueError("only a settled job can contain charged_units")
        if state in ("submitted", "uncertain"):
            reserved += quote
        if state == "uncertain":
            unclear.append(key)
        if state == "draft":
            drafts[key] = quote
    available = budget - spent - reserved
    report = {
        "budget_units": budget, "spent_units": spent, "reserved_units": reserved,
        "remaining_units": available, "unresolved_job_ids": unclear,
    }
    if consider is not None:
        if consider not in drafts:
            raise ValueError("the candidate must be a draft in the ledger")
        report["candidate"] = {
            "id": consider, "quoted_units": drafts[consider],
            "fits_remaining_budget": drafts[consider] <= available,
            "requires_reconciliation": bool(unclear),
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--consider", metavar="DRAFT_ID")
    args = parser.parse_args()
    try:
        data = json.loads(args.ledger.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(data, dict):
            raise ValueError("ledger must be a JSON object")
        report = summarize(data, args.consider)
    except (OSError, ValueError, KeyError) as error:
        print(f"ledger: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
