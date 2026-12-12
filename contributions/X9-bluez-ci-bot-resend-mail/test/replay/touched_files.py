#!/usr/bin/env python3
"""Create, empty, every existing file the recorded patches change: the bot checks that a series fits the repository."""
import json
import re
import sys
from pathlib import Path

for case in json.load(open(sys.argv[1]))["cases"]:
    for patch in case["patches"]:
        for name in re.findall(r"^--- a/(\S+)$", patch["diff"] or "", re.M):
            path = Path(sys.argv[2], name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
