#!/usr/bin/env python3
"""Set the teacher code. Only a salted SHA-256 hash is written to content/site.json.

    python3 tools/teacher_code.py NEWCODE
Codes ignore case, spaces and dashes (like class codes). A longer code is much harder to guess from the hash.
"""
import hashlib
import json
import re
import secrets
import sys
from pathlib import Path

code = re.sub(r"[\s\-_]", "", sys.argv[1]).upper()
salt = "studymode-teacher-" + secrets.token_hex(8)
path = Path(__file__).resolve().parent.parent / "content" / "site.json"
data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
data["teacher"] = {"salt": salt, "sha256": hashlib.sha256((salt + code).encode()).hexdigest(),
                   "note": "Only a hash of the teacher code is stored. Change the code: python3 tools/teacher_code.py NEWCODE"}
path.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("teacher code updated")
