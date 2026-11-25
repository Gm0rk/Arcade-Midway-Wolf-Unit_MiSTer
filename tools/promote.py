#!/usr/bin/env python3
"""Promote the Test copy of the core to Production.

Run from the Test copy. Lists the files that differ from the Production copy and,
with --copy or --zip, carries them over. Meant for the day a Test build has met
timing on every clock (tools/check_timing.py) and its features work on the MiSTer.

    python tools/promote.py PRODUCTION_DIR              list what would change
    python tools/promote.py PRODUCTION_DIR --copy       copy those files into PRODUCTION_DIR
    python tools/promote.py PRODUCTION_DIR --zip F.zip  write them to a zip, same paths

What it does and does not carry:
  - The Test copy's project files are named for Test (Arcade-Midway-Wolf-Unit_test.qpf,
    .qsf, .sdc, .srf), and those files and files.qip hold that name. They go to
    Production under Production's name (Arcade-Midway-Wolf-Unit.qpf and so on), with
    "Arcade-Midway-Wolf-Unit_test" in them written "Arcade-Midway-Wolf-Unit". The MRAs
    in mra/ go back to Production's form (tools/test_mras.py: no " [Test]" in the file
    name or <name>, no "_test" on <setname>, <rbf>Arcade-Midway-Wolf-Unit</rbf>); an MRA
    of another core goes as it is. No other file is changed on the way: the scripts and
    tools take the name from the project.
  - core_id.vh is the one other file that differs between the two copies and is never
    copied. A Production copy that has none yet (the first promotion) gets one with
    Production's value (CORE_NAME "MIDWAYW").
  - releases/, output_files/ and everything git ignores stay behind; COMMIT.md,
    which git ignores, goes with the rest.
  - Files that exist only in Production are listed, never deleted. A text file that
    differs only in its line endings counts as the same.
  - Timing gate: output_files/ of this copy must hold the timing report of the Test
    project that tools/check_timing.py passes (--dir D reads another folder).
    --no-timing-check skips it, for a change that touches no RTL, constraint or script
    that builds the core.
"""
import argparse
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_mras  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "Arcade-Midway-Wolf-Unit"
PROD = BASE                      # Production's project: Arcade-Midway-Wolf-Unit.qpf ...
TEST = BASE + "_test"            # Test's:               Arcade-Midway-Wolf-Unit_test.qpf ...
RENAMED = ("qpf", "qsf", "sdc", "srf")   # project files named for the project
HOLDS_NAME = ("files.qip",)              # and the file that lists the .sdc
CORE_ID = "core_id.vh"
TOP = BASE + ".sv"
EXTRA = ["COMMIT.md"]            # ignored by git, still part of every handover
LEFT_BEHIND = ("releases/",)     # built or generated here, never part of the source

PRODUCTION_CORE_ID = '''// --------------------------------------------------------------------------
//
// core_id.vh - which copy of the core this is: Test or Production
//
// With the project's own file names (Arcade-Midway-Wolf-Unit_test.qpf in
// Test, Arcade-Midway-Wolf-Unit.qpf in Production), the only file that differs
// between the Test and the Production copy of the core; tools/promote.py never
// copies it to Production. Changing it changes no logic.
//
//   CORE_NAME  the core's name in the CONF_STR (after "A."). MiSTer names the
//              core's config file after it.
//
// Production:  "MIDWAYW"
// Test:        "MIDWAYWT"
//
// --------------------------------------------------------------------------

`define CORE_NAME   "MIDWAYW"
'''


def is_test_mra(rel):
    """True for an MRA in mra/ that is in Test form"""
    if not (rel.startswith("mra/") and rel.endswith(".mra")):
        return False
    return test_mras.form_of(open(os.path.join(ROOT, rel), "rb").read()) == "test"


def production_name(rel):
    """where a Test file goes in Production: the project files lose the _test, the MRAs their [Test]"""
    if is_test_mra(rel):
        return test_mras.file_to_production(rel)
    folder, name = os.path.split(rel)
    for ext in RENAMED:
        if name == f"{TEST}.{ext}":
            return os.path.join(folder, f"{PROD}.{ext}")
    return rel


def production_bytes(rel):
    """what a Test file holds as a Production file"""
    data = open(os.path.join(ROOT, rel), "rb").read()
    if is_test_mra(rel):
        return test_mras.to_production(data)
    if production_name(rel) != rel or rel in HOLDS_NAME:
        data = data.replace(TEST.encode(), PROD.encode())
    return data


def same(x, y):
    """True when two files hold the same thing. A text file that differs only in
    its line endings (a Windows checkout has CRLF, the Test copy LF) is the same."""
    if x == y:
        return True
    if b"\0" in x[:8192] or b"\0" in y[:8192]:
        return False
    return x.replace(b"\r\n", b"\n") == y.replace(b"\r\n", b"\n")


def has_core_id(folder):
    return os.path.isfile(os.path.join(folder, CORE_ID))


def git_files(folder):
    """the files git tracks or would track in folder (ignored ones left out), or None"""
    try:
        out = subprocess.run(["git", "-C", folder, "ls-files", "-co", "--exclude-standard", "-z"],
                             capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return sorted(f for f in out.decode("utf-8").split("\0") if f)


def source_files(folder):
    files = git_files(folder)
    if files is None:
        sys.exit(f"{folder} is not a git working folder (git ls-files failed); run this from the Test copy")
    files = [f for f in files if f != CORE_ID and not f.startswith(LEFT_BEHIND) and not f.endswith(".zip")]
    for extra in EXTRA:
        if os.path.isfile(os.path.join(folder, extra)) and extra not in files:
            files.append(extra)
    return sorted(set(files))


def timing_ok(report_dir):
    summary = os.path.join(report_dir, f"{TEST}.sta.summary")
    if not os.path.isfile(summary):
        print(f"No {TEST}.sta.summary in {report_dir}: compile the Test project first, or use "
              "--no-timing-check for a change that touches nothing the core is built from.")
        return False
    run = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_timing.py"), "--dir", report_dir])
    return run.returncode == 0


def main():
    ap = argparse.ArgumentParser(description="Promote the Test copy of the core to Production.")
    ap.add_argument("production", help="the Production copy's project folder")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--copy", action="store_true", help="copy the files into the Production folder")
    mode.add_argument("--zip", metavar="FILE", help="write the files to a zip")
    ap.add_argument("--dir", default=os.path.join(ROOT, "output_files"),
                    help="the Test compilation's output_files folder (default: this copy's)")
    ap.add_argument("--no-timing-check", action="store_true", help="skip the timing gate")
    args = ap.parse_args()

    prod = os.path.abspath(args.production)
    if not os.path.isfile(os.path.join(prod, f"{PROD}.qpf")):
        sys.exit(f"{prod} has no {PROD}.qpf: not the Production copy's project folder")
    if os.path.isfile(os.path.join(prod, f"{TEST}.qpf")):
        sys.exit(f"{prod} has {TEST}.qpf, so it is a Test copy, not Production")
    if os.path.samefile(prod, ROOT):
        sys.exit("The Production folder is this folder")
    if not os.path.isfile(os.path.join(ROOT, f"{TEST}.qpf")):
        sys.exit(f"This folder has no {TEST}.qpf, so it is not the Test copy; run this from Test")

    if not args.no_timing_check and (args.copy or args.zip) and not timing_ok(args.dir):
        sys.exit("Not promoted: timing is not met (or not known).")

    changes = []          # (status, path in Production, bytes)
    for rel in source_files(ROOT):
        target = production_name(rel)
        theirs = os.path.join(prod, target)
        data = production_bytes(rel)
        if not os.path.isfile(theirs):
            changes.append(("new", target, data))
        elif not same(data, open(theirs, "rb").read()):
            changes.append(("changed", target, data))
    if not has_core_id(prod) and '`include "core_id.vh"' in open(os.path.join(ROOT, TOP), encoding="utf-8").read():
        changes.append(("new", CORE_ID, PRODUCTION_CORE_ID.encode("utf-8")))

    for status, target, _data in changes:
        print(f"{status:8s} {target}")
    if not changes:
        print("Production already has everything Test has.")
    in_prod = git_files(prod)
    if in_prod is not None:
        mine = {production_name(f) for f in source_files(ROOT)} | {CORE_ID}
        for rel in in_prod:
            if rel not in mine and not rel.startswith(LEFT_BEHIND) and rel not in EXTRA and not rel.endswith(".zip"):
                print(f"only in Production (left as it is): {rel}")
    print(f"{len(changes)} file(s) to promote")

    if args.copy:
        for _status, target, data in changes:
            dst = os.path.join(prod, target)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(data)
        print(f"copied into {prod}")
    elif args.zip and not changes:
        print("no zip written")
    elif args.zip:
        with zipfile.ZipFile(args.zip, "w", zipfile.ZIP_DEFLATED) as z:
            for _status, target, data in changes:
                z.writestr(target, data)
        print(f"wrote {args.zip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
