#!/usr/bin/env python3
"""Publish one PR's review: PENDING GitHub review (inline comments) + review.nvim notes.

Input JSON: {"n": int, "comments": [{"path","line","body"}], "notes": [{"file","line","note"}]}
A PENDING review is created only when comments is non-empty. Never submits / votes.
"""
import json, subprocess, sys

HOST = "code.corp.creditkarma.com"
REPO = "ck-private/assets_fraud-be-service"
SCRATCH = "/private/tmp/claude-504/-Users-tkolleh-IdeaProjects-assets-fraud-be-service-main/676462a0-9fa0-4e98-85ea-6fa85947cd5f/scratchpad/prs"
MAINPY = "/Users/tkolleh/ws/review.nvim/main/skills/review-nvim/main.py"
WT = "/Users/tkolleh/IdeaProjects/assets_fraud-be-service/main.pr-{n}-review"


def gh(args, payload=None):
    cmd = ["gh", "api", "--hostname", HOST] + args
    r = subprocess.run(cmd, input=json.dumps(payload) if payload else None,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"gh failed: {' '.join(args)}\n{r.stdout}\n{r.stderr}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def gh_list(path):
    r = subprocess.run(["gh", "api", "--hostname", HOST, path, "--paginate", "--jq", ".[] | @json"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"gh failed: {path}\n{r.stderr}")
    return [json.loads(l) for l in r.stdout.splitlines() if l.strip()]


def main(spec_path):
    spec = json.load(open(spec_path))
    n = spec["n"]
    pr = json.load(open(f"{SCRATCH}/{n}/pr.json"))
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    live = subprocess.run(["gh", "api", "--hostname", HOST, f"repos/{REPO}/pulls/{n}", "--jq", ".head.sha"],
                          capture_output=True, text=True).stdout.strip()
    print(f"PR {n}: reviewed head {head[:9]}, forge head {live[:9]}{'' if live == head else '  <-- MOVED'}")

    if spec["comments"]:
        reviews = gh_list(f"repos/{REPO}/pulls/{n}/reviews")
        pending = [r for r in reviews if r["state"] == "PENDING"]
        if pending:
            raise SystemExit(f"PR {n}: existing PENDING review {pending[0]['id']} — not overwriting")
        inline = [c for c in spec["comments"] if c.get("line")]
        # Findings with no in-hunk anchor go in the review body, prefixed by file.
        body = "\n\n".join(f"`{c['path']}`: {c['body']}" for c in spec["comments"] if not c.get("line"))
        created = gh([f"repos/{REPO}/pulls/{n}/reviews", "-X", "POST", "--input", "-"],
                     {"commit_id": head, "body": body,
                      "comments": [{"path": c["path"], "line": c["line"], "side": "RIGHT", "body": c["body"]}
                                   for c in inline]})
        rid = created["id"]
        back = gh_list(f"repos/{REPO}/pulls/{n}/reviews/{rid}/comments")
        anchored = [c for c in back if c.get("line") is not None or c.get("position") is not None]
        print(f"PR {n}: PENDING review {rid} state={created['state']} inline={len(back)}/{len(inline)} body_findings={len(spec['comments'])-len(inline)} anchored={len(anchored)}")

    for note in spec.get("notes", []):
        args = ["python3", MAINPY, "add", "--rev1", base, "--rev2", head, "--file", note["file"],
                "--author", "agent:claude-code", "--type", "note", "--content", note["note"]]
        if note.get("line"):
            args += ["--line", str(note["line"]), "--side", "new"]
        r = subprocess.run(args, cwd=WT.format(n=n), capture_output=True, text=True)
        if r.returncode != 0:
            print(f"PR {n}: note failed {note['file']}:{note.get('line')}: {r.stderr.strip()}")
    if spec.get("notes"):
        r = subprocess.run(["python3", MAINPY, "read", "--rev1", base, "--rev2", head],
                           cwd=WT.format(n=n), capture_output=True, text=True)
        print(f"PR {n}: review.nvim notes now: {r.stdout.count('agent:claude-code')} agent rows")
        print(f"PR {n}: open with  cd {WT.format(n=n)} && nvim -c 'Review commits {base} {head}'")


if __name__ == "__main__":
    main(sys.argv[1])
