"""Ensure this project's learning-notes directory exists and is ignored by Git.

Idempotent: run at the start of every Create or Change invocation. It never
edits the repository's own .gitignore or Git index; it writes a .gitignore
containing `*` inside the notes directory, which hides the whole directory
(including that file) from Git. Output is one JSON object on stdout.
"""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
from session_start import git_root, state_candidate


IGNORE_TEXT = "# Created by VibeWise: keep these learning notes out of Git.\n*\n"


def tracked_files(root, state):
    """Notes already committed stay tracked despite ignore rules; report them."""
    if root is None or shutil.which("git") is None:
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--",
             state.relative_to(root).as_posix()],
            capture_output=True, timeout=10, check=True,
        )
    except (OSError, subprocess.SubprocessError, ValueError):
        return None  # Unknown, not "nothing tracked".
    return [p for p in result.stdout.decode("utf-8", "replace").split("\0") if p]


def ensure(cwd):
    cwd = Path(cwd)
    if not cwd.is_absolute() or not cwd.is_dir():
        raise ValueError("Use an existing absolute project working directory.")
    cwd = cwd.resolve()
    root = git_root(cwd)
    state = state_candidate(cwd)
    created = False
    if state is None:
        # New notes go at the repository root, or the starting folder without Git.
        state = (root or cwd) / ".vibe-wise"
        state.mkdir(mode=0o700)
        created = True
    elif state.is_symlink() or not state.is_dir():
        raise ValueError("Notes path is not a real directory; nothing changed: " + str(state))

    ignore = state / ".gitignore"
    if ignore.is_symlink() or (ignore.exists() and not ignore.is_file()):
        raise ValueError("Notes .gitignore is not a regular file; left unchanged: " + str(ignore))
    if not ignore.exists():
        ignore.write_text(IGNORE_TEXT, encoding="utf-8")
        ignore_status = "added"
    elif "*" in (line.strip() for line in ignore.read_text(encoding="utf-8").splitlines()):
        ignore_status = "present"
    else:
        ignore_status = "custom"  # Someone wrote their own rules; don't override them.

    return {
        "status": "ok", "state": str(state), "created": created,
        "ignore": ignore_status, "tracked": tracked_files(root, state),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", required=True)
    args = parser.parse_args()
    try:
        result = ensure(args.cwd)
    except (OSError, ValueError, UnicodeError) as error:
        print(json.dumps({"status": "error", "message": str(error)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
