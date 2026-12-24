"""Test the function that the model wrote (saved in results.json) on 6 inputs.

Read generated code before you run it. This one was read first and is harmless.
"""
import json
import re
from pathlib import Path

answer = json.loads(Path(__file__).with_name("results.json").read_text("utf-8"))["Code generation"]["answer"]
space = {}
exec(re.sub(r"```(?:python)?", "", answer), space)

cases = {"BN-12345": True, "BN-1234": False, "BN-123456": False,
         "XBN-12345": False, "bn-12345": False, "BN-12a45": False}
passed = 0
for text, expected in cases.items():
    got = space["is_valid_id"](text)
    passed += got is expected
    print(f"{text:<12} expected {expected!s:<6} got {got!s:<6} {'ok' if got is expected else 'WRONG'}")
print(f"{passed}/{len(cases)} passed")
