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

# Keep pids as a legacy (v1) controller only, matching devices on this
# Android GKI kernel. Without this, cgroup2 default hierarchy claims pids at
# boot and Android enables it in /sys/fs/cgroup, making a v1 pids mount EBUSY.
pids_path = os.path.join(kroot, "kernel/cgroup/pids.c")
pids_text = open(pids_path, encoding="utf-8").read()
pids_needle = "\t.legacy_cftypes\t= pids_files,\n\t.dfl_cftypes\t= pids_files,\n"
assert pids_text.count(pids_needle) == 1, "pids_cgrp_subsys layout unexpected"
pids_text = pids_text.replace(pids_needle, "\t.legacy_cftypes\t= pids_files,\n", 1)
open(pids_path, "w", encoding="utf-8", newline="\n").write(pids_text)
assert ".dfl_cftypes\t= pids_files" not in pids_text
print("pids v1-only: .dfl_cftypes cleared, .legacy_cftypes preserved")
