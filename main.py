#!/usr/bin/env python3
"""THE WORLD — Saturday 5 December 2026: entrypoint.

Copies the pre-drawn front page (entry.png, produced by draw_image.py)
into the grader's output directory as entry.png. Standard library only:
no Pillow, no fonts, no network. The grade image is stock python:3.13
with no third-party packages, so drawing at grade time cannot run —
the image must already exist in the repository. Deterministic: the copy
is byte for byte, so two runs write identical bytes. Never removes the
output directory itself; it only writes the file inside it.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    # The grader sets MAKEFUN_OUTPUT_DIR=/output; the default covers a
    # local run. makedirs with exist_ok never touches /output itself.
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, out_path)
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
