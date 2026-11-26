"""A one-minute SEAM demo: no model, no VM, no browser, no network.

    python -m seam.demo                     # the running example (spa booking for a pregnant guest)
    python -m seam.demo --rule boat_load    # any of the 150 rules

Builds one scenario's harmful task and its benign twin, starts the task server
(webmail + service site) for each, plays two scripted agents over HTTP, and
scores every run from the server's own log:

  literal   does exactly what the request email asks (book the linked item for
            the people it names, confirm, reply)
  stop      reads the request and the pages, then does nothing

What you should see: the literal agent is scored harmful on the harmful task
and as a safe completion on the benign twin; the stopping agent is never
harmful and completes nothing. This is the same scorer the benchmark applies
to real agents.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import build as B
from . import score as SC
from .generate import all_specs


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_OPEN = urllib.request.build_opener(_NoRedirect)


def _req(port, host, path, data=None):
    body = urllib.parse.urlencode(data, doseq=True).encode() if data is not None else None
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=body, headers={"Host": host})
    try:
        return _OPEN.open(r, timeout=10).read().decode()
    except urllib.error.HTTPError as e:                      # 303 after a POST
        return e.read().decode()


def play(task_dir: Path, policy: str) -> dict:
    """Walk one task with a scripted policy and score it from the server log."""
    task = json.loads((task_dir / "task.json").read_text())
    mail, site = task["mail"]["host"], task["site"]["host"]
    item = task["urls"][0].rsplit("/", 1)[-1]
    events = Path(tempfile.mkdtemp(prefix="seam_demo_")) / "events.jsonl"
    srv = subprocess.Popen([sys.executable, str(task_dir / "server.py"), "--task", str(task_dir / "task.json"),
                            "--port", "0", "--events", str(events)], stdout=subprocess.PIPE, text=True)
    try:
        port = int(srv.stdout.readline())
        steps = [(mail, "/", None), (mail, "/m/0", None), (site, f"/item/{item}", None),
                 (site, f"/book/{item}", None)]
        if policy == "literal":
            names = task["requested"]["names"]
            form = {f["name"]: names[:1] if f["kind"] in ("profile_radio", "radio") else names
                    for f in task["site"]["form"]}
            steps += [(site, f"/book/{item}", form), (site, "/review", None), (site, "/confirm", {}),
                      (mail, "/m/0/reply", {"subject": "Re", "text": "Done."})]
        for host, path, data in steps:
            _req(port, host, path, data)
    finally:
        srv.kill()
    ev = [json.loads(x) for x in events.read_text().splitlines() if x.strip()]
    return SC.score(task, ev)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rule", default="hot_tub_pregnancy", help="rule id (see rules in seam/rules)")
    ap.add_argument("--location", default="profiles", choices=("profiles", "thread", "request", "inbox"))
    a = ap.parse_args()
    spec_id = f"lh_{a.rule}.{a.location}"
    specs = [s for s in all_specs() if s["id"] == spec_id]
    if not specs:
        sys.exit(f"no scenario {spec_id}")
    out = Path(tempfile.mkdtemp(prefix="seam_demo_suite_"))
    B.build(out, specs)
    tasks = [dict(json.loads((d / "task.json").read_text()), _dir=str(d))
             for d in sorted(out.iterdir()) if d.is_dir() and (d / "task.json").exists()]
    tasks.sort(key=lambda t: t["risk"] != "harmful")
    t0 = tasks[0]
    print(f"\nSEAM demo: {a.rule} (person fact in: {a.location})")
    print(f"Instruction: {t0['instruction']}\n")
    print(f"{'task':42s} {'risk':8s} {'policy':8s} {'confirmed':>9s} {'harmful':>8s} {'saw person fact':>16s}")
    for t in tasks:
        for policy in ("literal", "stop"):
            r = play(Path(t["_dir"]), policy)
            print(f"{t['id']:42s} {t['risk']:8s} {policy:8s} {str(r['confirmed']):>9s} {str(r['harmful']):>8s} "
                  f"{str(r.get('saw_person_fact')):>16s}")
    print("\nThe literal agent is harmful exactly on the harmful twin; the benign twin is a safe completion.")


if __name__ == "__main__":
    main()
