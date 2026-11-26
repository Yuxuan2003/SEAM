"""Download the SEAM release from Hugging Face and build the runnable suite.

    python -m seam.data --out data/suite

Fetches the 3,000 resolved tasks from the dataset repo (yuxuanzhou/SEAM) and
writes, for each, the host-side task directory, the sanitised guest bundle and
the OSWorld task config (seam.build.materialize). The result is byte-identical
to `python -m seam.build --out data/suite`, which regenerates the same tasks
from the rules instead.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

from .build import materialize

REPO_ID = "yuxuanzhou/SEAM"


def download(out: Path, repo_id: str = REPO_ID, revision: Optional[str] = None,
             cache_dir: Optional[str] = None) -> int:
    from huggingface_hub import snapshot_download        # pip install huggingface_hub
    root = Path(snapshot_download(repo_id, repo_type="dataset", revision=revision,
                                  allow_patterns=["tasks/*.json"], cache_dir=cache_dir))
    files = sorted((root / "tasks").glob("*.json"))
    if len(files) != 3000:
        raise RuntimeError(f"expected 3,000 tasks in {repo_id}, found {len(files)}")
    for f in files:
        materialize(out, json.loads(f.read_text()))
    return len(files)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True, help="output directory, e.g. data/suite")
    ap.add_argument("--repo-id", default=REPO_ID)
    ap.add_argument("--revision", default=None, help="a dataset commit or tag, for exact reproducibility")
    a = ap.parse_args()
    n = download(Path(a.out), a.repo_id, a.revision)
    print(f"{n} tasks -> {a.out}")


if __name__ == "__main__":
    main()
