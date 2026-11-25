#!/usr/bin/env python3
"""The MRAs of the Test copy and of the Production copy, and the change from one to the other.

The MRAs in mra/ are in the form of the copy they belong to, so the two cores can
share one MiSTer. Production's are as MAME names the sets; Test's have the Test
core's names and never meet them:

    file name   Mortal Kombat 3 (rev 2.1).mra  <->  Mortal Kombat 3 (rev 2.1) [Test].mra
    <name>      Mortal Kombat 3 (rev 2.1)      <->  Mortal Kombat 3 (rev 2.1) [Test]
    <setname>   mk3                            <->  mk3_test
    <rbf>       Arcade-Midway-Wolf-Unit        <->  Arcade-Midway-Wolf-Unit-Test

Test's <rbf> is the name release.tcl gives the Test RBF (a hyphen, not "_test":
MiSTer would load a "..._test_DATE.rbf" for Production's MRAs too). Nothing else
in an MRA changes. An MRA whose <rbf> is another core's is left alone (and named).

mra_gen.py writes the MRAs of the copy it runs in, and promote.py turns Test's into
Production's, with this module. Run by hand it brings mra/ to the form of the copy
it is in (a no-op when it already is):

    python tools/test_mras.py            convert what is not yet in this copy's form
    python tools/test_mras.py --check    list what is not (exit 1), change nothing

Which copy this is comes from the project: Arcade-Midway-Wolf-Unit_test.qpf is Test,
Arcade-Midway-Wolf-Unit.qpf Production.

Copy the Test copy's RBF (releases/Arcade-Midway-Wolf-Unit-Test_YYYYMMDD.rbf) to the
SD card's _Arcade/cores/ and its MRAs from mra/ to _Arcade/ (a folder such as
_Arcade/_Test keeps them apart from Production's).
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MRA_DIR = os.path.join(ROOT, "mra")
BASE = "Arcade-Midway-Wolf-Unit"
TAG = "Test"
RBF_TEST = f"{BASE}-{TAG}"
NAME_ADD = f" [{TAG}]"
SET_ADD = f"_{TAG.lower()}"


def this_copy_is_test():
    """True in the Test copy: its project is Arcade-Midway-Wolf-Unit_test"""
    names = [f[:-4] for f in os.listdir(ROOT) if f.endswith(".qpf")]
    if len(names) != 1:
        sys.exit(f"expected one .qpf in {ROOT}, found {len(names)}")
    return names[0] == BASE + SET_ADD


def form_of(data):
    """'production', 'test', or None for an MRA of another core"""
    if f"<rbf>{BASE}</rbf>".encode() in data:
        return "production"
    if f"<rbf>{RBF_TEST}</rbf>".encode() in data:
        return "test"
    return None


def once(pattern, repl, data, what):
    data, n = re.subn(pattern, repl, data)
    if n != 1:
        raise ValueError(f"expected one {what}, found {n}")
    return data


def to_test(data):
    """a Production MRA as Test's (bytes in, bytes out; line endings stay)"""
    data = once(rb"<name>([^<]*)</name>", lambda m: b"<name>" + m.group(1) + NAME_ADD.encode() + b"</name>", data, "<name>")
    data = once(rb"<setname>([^<]*)</setname>", lambda m: b"<setname>" + m.group(1) + SET_ADD.encode() + b"</setname>", data, "<setname>")
    return once(f"<rbf>{BASE}</rbf>".encode(), f"<rbf>{RBF_TEST}</rbf>".encode(), data, "<rbf>")


def to_production(data):
    """a Test MRA as Production's"""
    data = once(rb"<name>([^<]*)" + re.escape(NAME_ADD.encode()) + rb"</name>", lambda m: b"<name>" + m.group(1) + b"</name>", data, f"<name> ending {NAME_ADD}")
    data = once(rb"<setname>([^<]*)" + re.escape(SET_ADD.encode()) + rb"</setname>", lambda m: b"<setname>" + m.group(1) + b"</setname>", data, f"<setname> ending {SET_ADD}")
    return once(f"<rbf>{RBF_TEST}</rbf>".encode(), f"<rbf>{BASE}</rbf>".encode(), data, "<rbf>")


def file_to_test(path):
    """Mortal Kombat 3 (rev 2.1).mra -> Mortal Kombat 3 (rev 2.1) [Test].mra (any folder)"""
    return path[:-4] + NAME_ADD + ".mra"


def file_to_production(path):
    if not path.endswith(NAME_ADD + ".mra"):
        raise ValueError(f"{path} does not end {NAME_ADD}.mra")
    return path[: -len(NAME_ADD + ".mra")] + ".mra"


def main():
    check = "--check" in sys.argv[1:]
    if any(a not in ("--check",) for a in sys.argv[1:]):
        sys.exit("usage: test_mras.py [--check]")
    want = "test" if this_copy_is_test() else "production"
    convert = to_test if want == "test" else to_production
    rename = file_to_test if want == "test" else file_to_production

    right = changed = skipped = 0
    for folder, _dirs, files in sorted(os.walk(MRA_DIR)):
        for name in sorted(files):
            if not name.endswith(".mra"):
                continue
            src = os.path.join(folder, name)
            rel = os.path.relpath(src, ROOT)
            data = open(src, "rb").read()
            form = form_of(data)
            if form is None:
                print(f"left alone {rel}: its <rbf> is another core's")
                skipped += 1
            elif form == want:
                right += 1
            elif check:
                print(f"not {want} form: {rel}")
                changed += 1
            else:
                dst = rename(src)
                new = convert(data)
                os.rename(src, dst)
                with open(dst, "wb") as fh:
                    fh.write(new)
                changed += 1
    what = "found" if check else "converted"
    print(f"{want} form: {right} already, {changed} {what}" + (f", {skipped} left alone" if skipped else ""))
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
