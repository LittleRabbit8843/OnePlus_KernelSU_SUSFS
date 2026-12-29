#!/usr/bin/env python3
import sys, os, json, hashlib, shutil
here = os.path.dirname(os.path.abspath(__file__))
kroot = sys.argv[1]
manifest = json.load(open(os.path.join(here, "manifest.json")))
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
for item in manifest["files"]:
    rel = item["path"]
    dst = os.path.join(kroot, rel)
    cur = sha(dst)
    assert cur == item["orig_sha256"], f"pre-image sha mismatch for {rel}: {cur} != {item['orig_sha256']}"
    shutil.copyfile(os.path.join(here, "files", rel), dst)
    ncur = sha(dst)
    assert ncur == item["new_sha256"], f"post-copy sha mismatch for {rel}"
    print("applied kabi-zero file OK:", rel)
vsha = sha(os.path.join(kroot, "kernel/module/version.c"))
assert vsha == manifest["version_c_sha256"], f"version.c modified! {vsha}"
print("kernel/module/version.c untouched confirmed:", vsha)
