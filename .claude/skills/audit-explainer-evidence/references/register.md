# Evidence register

Use a small JSON file with `sources` and `claims` lists. Each entry has a unique
`id`. Source entries also take `origin`, `url` and `checked_at`. Give
reports based on the same original notice the same origin. Use an HTTPS URL and
an ISO 8601 timestamp with an explicit offset or `Z`.

Each claim takes `kind`, `line` for the narration or visual text, and a `sources`
list of source IDs. For an attributed statement, inference, or illustration add
`on_screen_note`. Illustrations may have an empty source list. Add
`recheck_hours` to claims that can go stale. Use `minimum_origins` when the
editor needs more than one independent origin.

The example URLs use the reserved `example.org` domain. The helper checks
references, freshness and origin counts from your entries. Editorial review
still checks what each source actually says.

| Exit | Meaning |
| --- | --- |
| 0 | All rows meet the stated structural requirements |
| 1 | At least one claim needs review |
| 2 | Invalid register, timestamp or file |
