"""Attributes a stage/sub-stage segment to a Docs/Specs/<dir>/ spec directory.

Per the spec's non-goal of finer splitting: a segment touching more than one spec
dir still maps to exactly one (first match wins). Sessions with no
Docs/Specs/<dir>/ write produce no attribution.
"""

import re
from pathlib import Path

SPEC_DIR_RE = re.compile(r"Docs[/\\]Specs[/\\]([^/\\]+)[/\\]")


def attribute_segment(write_paths, git_branch, repo_root):
    del git_branch
    for path in write_paths:
        match = SPEC_DIR_RE.search(path)
        if match and (Path(repo_root) / "Docs" / "Specs" / match.group(1)).is_dir():
            return match.group(1)

    return None
