"""The reuse decision block of a missing-row plan. gen.py writes it and l3check.py requires it line
for line, so the two cannot drift. Facts come from spec/candidates.json (tools/candidates.py)."""
HEAD = "## Reuse-first decision"
DECIDE = {"no": "Rejected.",
          "partial": "Not adopted. It fits part of the feature only, and adopting that part is still open.",
          "test aid only": "Not adopted. It is a test aid only, and adopting it for tests is still open."}

def block(feature, c):
    unread = c["unread"]
    return "\n".join([HEAD, "",
        "- **Candidate**: `%s`" % c["repo"],
        "- **Licence**: %s, read in `%s`" % (c["licence"], c["licence_file"]),
        "- **Decision**: %s" % DECIDE[c["verdict"]],
        "- **Reason** (from the gap matrix, not run here): %s" % c["reason"],
        "- **Search record**: `bench/reuse/%s.json`" % feature,
        "- **Permissive results not read**: %d" % len(unread) + (": " + ", ".join("`%s`" % x for x in unread) if unread else "")]) + "\n"
