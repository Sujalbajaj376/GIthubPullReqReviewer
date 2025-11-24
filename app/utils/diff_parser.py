import re
from typing import List, Dict


def parse_unified_diff(diff_text: str) -> List[Dict]:
    """
    Parse a unified diff text into a list of file change dicts:
    [{ 'filename': str, 'patch': str }]

    This parser handles GitHub-style per-file patches (with 'diff --git') and
    simple unified diffs containing '+++ b/...' lines.
    """
    if not diff_text:
        return []

    lines = diff_text.splitlines()
    files = []
    cur = None

    def close_current():
        if cur and cur.get("filename"):
            files.append({
                "filename": cur.get("filename"),
                "patch": "\n".join(cur.get("patch_lines", [])),
            })

    for line in lines:
        if line.startswith("diff --git"):
            # start a new file block
            close_current()
            cur = {"filename": None, "patch_lines": [line]}
        elif line.startswith("--- "):
            # extract filename from --- a/xxx
            if not cur:
                cur = {"filename": None, "patch_lines": []}
            fname = line[4:].strip()
            fname = re.sub(r"^a/", "", fname)
            if not cur.get("filename"):
                cur["filename"] = fname
            cur["patch_lines"].append(line)
        elif line.startswith("+++ "):
            # extract filename from +++ b/xxx (prefer this over ---)
            if not cur:
                cur = {"filename": None, "patch_lines": []}
            fname = line[4:].strip()
            fname = re.sub(r"^b/", "", fname)
            cur["filename"] = fname
            cur["patch_lines"].append(line)
        elif cur is not None:
            cur["patch_lines"].append(line)

    close_current()
    return files
