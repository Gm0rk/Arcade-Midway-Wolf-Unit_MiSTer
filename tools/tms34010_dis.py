#!/usr/bin/env python3
# ============================================================================
#  tms34010_dis.py - a TMS34010 disassembler for the games' program ROMs
#
#  Written from the instruction table of MAME's 34010dsm.cpp (read as text,
#  not copied: the mnemonics follow its output). 16-bit words, little
#  endian; 32-bit operands low word first; addresses are bit addresses
#  (the program ROM starts at FF800000h). The 34020 instructions are not
#  decoded (they print as DW).
#
#  Usage: tms34010_dis.py PROGRAM.BIN ADDRESS [COUNT]   list COUNT instructions
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

ROM_BIT = 0xFF800000

CC = {0x0: "  ", 0x1: "P ", 0x2: "LS", 0x3: "HI", 0x4: "LT", 0x5: "GE", 0x6: "LE", 0x7: "GT",
      0x8: "C ", 0x9: "NC", 0xA: "EQ", 0xB: "NE", 0xC: "V ", 0xD: "NV", 0xE: "N ", 0xF: "NN"}


class Image:
    def __init__(self, data, base=ROM_BIT):
        self.d = data
        self.base = base

    def w(self, a):
        o = (a - self.base) >> 3
        return self.d[o] | (self.d[o + 1] << 8)

    def l(self, a):
        return self.w(a) | (self.w(a + 16) << 16)

    def inside(self, a):
        o = (a - self.base) >> 3
        return 0 <= o < len(self.d) - 1


def reg(n, f):
    return "SP" if n == 15 else f"{f}{n}"


def hx(v):
    return f"{v:X}h"


def dis(img, pc):
    """-> (text, nwords, info) ; info: dict with kind/target for branches"""
    op = img.w(pc)
    pos = pc + 16
    info = {}

    def r16():
        nonlocal pos
        v = img.w(pos)
        pos += 16
        return v

    def r32():
        nonlocal pos
        v = img.l(pos)
        pos += 32
        return v

    rs = (op >> 5) & 15
    rd = op & 15
    f = "B" if op & 0x10 else "A"
    S = reg(rs, f)
    D = reg(rd, f)
    fld = "1" if op & 0x200 else "0"
    sub = op & 0x01E0
    hi = op & 0xFE00
    t = None

    def rel16():
        v = r16()
        if v & 0x8000:
            v -= 0x10000
        tgt = (pc + 32 + (v << 4)) & 0xFFFFFFFF
        info["target"] = tgt
        return hx(tgt)

    def rel8():
        v = op & 0xFF
        if v & 0x80:
            v -= 0x100
        tgt = (pc + 16 + (v << 4)) & 0xFFFFFFFF
        info["target"] = tgt
        return hx(tgt)

    def rel5():
        v = (op >> 5) & 0x1F
        if op & 0x0400:
            v = -v
        tgt = (pc + 16 + (v << 4)) & 0xFFFFFFFF
        info["target"] = tgt
        return hx(tgt)

    if hi == 0x0000:
        t = {0x20: f"REV    {D}", 0x100: "EMU", 0x120: f"EXGPC  {D}", 0x140: f"GETPC  {D}", 0x160: f"JUMP   {D}",
             0x180: f"GETST  {D}", 0x1A0: f"PUTST  {D}", 0x1C0: "POPST", 0x1E0: "PUSHST"}.get(sub)
    elif hi == 0x0200:
        if sub == 0x100: t = "NOP"
        elif sub == 0x120: t = "CLRC"
        elif sub == 0x140:
            a = r32(); b = r32(); t = f"MOVB   @{hx(a)},@{hx(b)}"
        elif sub == 0x160: t = "DINT"
        elif sub == 0x180: t = f"ABS    {D}"
        elif sub == 0x1A0: t = f"NEG    {D}"
        elif sub == 0x1C0: t = f"NEGB   {D}"
        elif sub == 0x1E0: t = f"NOT    {D}"
    elif hi in (0x0400, 0x0600):
        if sub == 0x100: t = f"SEXT   {D},{fld}"
        elif sub == 0x120: t = f"ZEXT   {D},{fld}"
        elif sub in (0x140, 0x160):
            t = f"SETF   {hx((op & 0x1f) or 0x20)},{(op >> 5) & 1},{fld}"
        elif sub == 0x180:
            a = r32(); t = f"MOVE   {D},@{hx(a)},{fld}"
        elif sub == 0x1A0:
            a = r32(); t = f"MOVE   @{hx(a)},{D},{fld}"
        elif sub == 0x1C0:
            a = r32(); b = r32(); t = f"MOVE   @{hx(a)},@{hx(b)},{fld}"
        elif sub == 0x1E0:
            if op & 0x200:
                a = r32(); t = f"MOVE   @{hx(a)},{D}"
            else:
                a = r32(); t = f"MOVB   {D},@{hx(a)}"
            info["abs"] = a
    elif hi == 0x0800:
        if sub == 0x100: t = f"TRAP   {hx(op & 0x1f)}"
        elif sub == 0x120: t = f"CALL   {D}"; info["kind"] = "call"
        elif sub == 0x140: t = "RETI"; info["kind"] = "ret"
        elif sub == 0x160: t = "RETS" + (f"   {hx(op & 0x1f)}" if op & 0x1f else ""); info["kind"] = "ret"
        elif sub == 0x180:
            m = r16(); t = f"MMTM   {D},{reglist(m, True, f)}"
        elif sub == 0x1A0:
            m = r16(); t = f"MMFM   {D},{reglist(m, False, f)}"
        elif sub == 0x1C0:
            v = r16(); t = f"MOVI   {hx(v)},{D}"; info["imm"] = v
        elif sub == 0x1E0:
            v = r32(); t = f"MOVI   {hx(v)},{D}"; info["imm"] = v
    elif hi == 0x0A00:
        if sub == 0x100: v = r16(); t = f"ADDI   {hx(v)},{D}"
        elif sub == 0x120: v = r32(); t = f"ADDI   {hx(v)},{D}"
        elif sub == 0x140: v = (~r16()) & 0xFFFF; t = f"CMPI   {hx(v)},{D}"; info["imm"] = v
        elif sub == 0x160: v = (~r32()) & 0xFFFFFFFF; t = f"CMPI   {hx(v)},{D}"; info["imm"] = v
        elif sub == 0x180: v = (~r32()) & 0xFFFFFFFF; t = f"ANDI   {hx(v)},{D}"
        elif sub == 0x1A0: v = r32(); t = f"ORI    {hx(v)},{D}"
        elif sub == 0x1C0: v = r32(); t = f"XORI   {hx(v)},{D}"
        elif sub == 0x1E0: v = (~r16()) & 0xFFFF; t = f"SUBI   {hx(v)},{D}"
    elif hi == 0x0C00:
        if sub == 0x100: v = (~r32()) & 0xFFFFFFFF; t = f"SUBI   {hx(v)},{D}"
        elif sub == 0x120: t = f"CALLR  {rel16()}"; info["kind"] = "callr"
        elif sub == 0x140:
            a = r32(); t = f"CALLA  {hx(a)}"; info["kind"] = "calla"; info["target"] = a
        elif sub == 0x160: t = "EINT"
        elif sub == 0x180: t = f"DSJ    {D},{rel16()}"
        elif sub == 0x1A0: t = f"DSJEQ  {D},{rel16()}"
        elif sub == 0x1C0: t = f"DSJNE  {D},{rel16()}"
        elif sub == 0x1E0: t = "SETC"
    elif hi == 0x0E00:
        t = {0x100: "PIXBLT L,L", 0x120: "PIXBLT L,XY", 0x140: "PIXBLT XY,L", 0x160: "PIXBLT XY,XY",
             0x180: "PIXBLT B,L", 0x1A0: "PIXBLT B,XY", 0x1C0: "FILL   L", 0x1E0: "FILL   XY"}.get(sub)
    elif hi in (0x1000, 0x1200):
        k = (op >> 5) & 0x1F or 0x20
        t = f"INC    {D}" if (op & 0x3E0) == 0x20 else f"ADDK   {hx(k)},{D}"
    elif hi in (0x1400, 0x1600):
        k = (op >> 5) & 0x1F or 0x20
        t = f"DEC    {D}" if (op & 0x3E0) == 0x20 else f"SUBK   {hx(k)},{D}"
    elif hi in (0x1800, 0x1A00):
        t = f"MOVK   {hx((op >> 5) & 0x1F or 0x20)},{D}"
    elif hi in (0x1C00, 0x1E00):
        t = f"BTST   {hx((~op >> 5) & 0x1F)},{D}"
    elif hi in (0x2000, 0x2200): t = f"SLA    {hx((op >> 5) & 0x1F)},{D}"
    elif hi in (0x2400, 0x2600): t = f"SLL    {hx((op >> 5) & 0x1F)},{D}"
    elif hi in (0x2800, 0x2A00): t = f"SRA    {hx(32 - ((op >> 5) & 0x1F))},{D}"
    elif hi in (0x2C00, 0x2E00): t = f"SRL    {hx(32 - ((op >> 5) & 0x1F))},{D}"
    elif hi in (0x3000, 0x3200): t = f"RL     {hx((op >> 5) & 0x1F)},{D}"
    elif hi in (0x3800, 0x3A00, 0x3C00, 0x3E00): t = f"DSJS   {D},{rel5()}"
    elif hi == 0x4000: t = f"ADD    {S},{D}"
    elif hi == 0x4200: t = f"ADDC   {S},{D}"
    elif hi == 0x4400: t = f"SUB    {S},{D}"
    elif hi == 0x4600: t = f"SUBB   {S},{D}"
    elif hi == 0x4800: t = f"CMP    {S},{D}"
    elif hi == 0x4A00: t = f"BTST   {S},{D}"
    elif hi in (0x4C00, 0x4E00):
        if not (op & 0x200): t = f"MOVE   {S},{D}"
        else:
            of = "A" if f == "B" else "B"
            t = f"MOVE   {S},{reg(rd, of)}"
    elif hi == 0x5000: t = f"AND    {S},{D}"
    elif hi == 0x5200: t = f"ANDN   {S},{D}"
    elif hi == 0x5400: t = f"OR     {S},{D}"
    elif hi == 0x5600: t = f"XOR    {S},{D}" if rs != rd else f"CLR    {D}"
    elif hi == 0x5800: t = f"DIVS   {S},{D}"
    elif hi == 0x5A00: t = f"DIVU   {S},{D}"
    elif hi == 0x5C00: t = f"MPYS   {S},{D}"
    elif hi == 0x5E00: t = f"MPYU   {S},{D}"
    elif hi == 0x6000: t = f"SLA    {S},{D}"
    elif hi == 0x6200: t = f"SLL    {S},{D}"
    elif hi == 0x6400: t = f"SRA    {S},{D}"
    elif hi == 0x6600: t = f"SRL    {S},{D}"
    elif hi == 0x6800: t = f"RL     {S},{D}"
    elif hi == 0x6A00: t = f"LMO    {S},{D}"
    elif hi == 0x6C00: t = f"MODS   {S},{D}"
    elif hi == 0x6E00: t = f"MODU   {S},{D}"
    elif hi in (0x8000, 0x8200): t = f"MOVE   {S},*{D},{fld}"
    elif hi in (0x8400, 0x8600): t = f"MOVE   *{S},{D},{fld}"
    elif hi in (0x8800, 0x8A00): t = f"MOVE   *{S},*{D},{fld}"
    elif hi == 0x8C00: t = f"MOVB   {S},*{D}"
    elif hi == 0x8E00: t = f"MOVB   *{S},{D}"
    elif hi in (0x9000, 0x9200): t = f"MOVE   {S},*{D}+,{fld}"
    elif hi in (0x9400, 0x9600): t = f"MOVE   *{S}+,{D},{fld}"
    elif hi in (0x9800, 0x9A00): t = f"MOVE   *{S}+,*{D}+,{fld}"
    elif hi == 0x9C00: t = f"MOVB   *{S},*{D}"
    elif hi in (0xA000, 0xA200): t = f"MOVE   {S},-*{D},{fld}"
    elif hi in (0xA400, 0xA600): t = f"MOVE   -*{S},{D},{fld}"
    elif hi in (0xA800, 0xAA00): t = f"MOVE   -*{S},-*{D},{fld}"
    elif hi == 0xAC00:
        v = r16(); t = f"MOVB   {S},*{D}({hx(v)})"
    elif hi == 0xAE00:
        v = r16(); t = f"MOVB   *{S}({hx(v)}),{D}"
    elif hi in (0xB000, 0xB200):
        v = r16(); t = f"MOVE   {S},*{D}({hx(v)}),{fld}"
    elif hi in (0xB400, 0xB600):
        v = r16(); t = f"MOVE   *{S}({hx(v)}),{D},{fld}"
    elif hi in (0xB800, 0xBA00):
        v = r16(); w = r16(); t = f"MOVE   *{S}({hx(v)}),*{D}({hx(w)}),{fld}"
    elif hi == 0xBC00:
        v = r16(); w = r16(); t = f"MOVB   *{S}({hx(v)}),*{D}({hx(w)})"
    elif 0xC000 <= hi <= 0xCE00:
        c = CC[(op >> 8) & 0xF]
        lo = op & 0xFF
        if lo == 0x80:
            a = r32(); t = f"JA{c}   {hx(a)}"; info["target"] = a
        elif lo == 0:
            t = f"JR{c}   {rel16()}"
        else:
            t = f"JR{c}   {rel8()}"
        info["kind"] = "jump" if (op >> 8) & 0xF == 0 else "cond"
        info["cc"] = (op >> 8) & 0xF
    elif hi in (0xD000, 0xD200):
        v = r16(); t = f"MOVE   *{S}({hx(v)}),*{D}+,{fld}"
    elif hi in (0xD400, 0xD600):
        if sub == 0x000:
            a = r32(); t = f"MOVE   @{hx(a)},*{D}+,{fld}"
        elif sub == 0x100:
            t = f"EXGF   {D},{fld}"
    elif hi == 0xDE00:
        t = {0x100: "LINE 0", 0x180: "LINE 1"}.get(sub)
    elif hi == 0xE000: t = f"ADDXY  {S},{D}"
    elif hi == 0xE200: t = f"SUBXY  {S},{D}"
    elif hi == 0xE400: t = f"CMPXY  {S},{D}"
    elif hi == 0xE600: t = f"CPW    {S},{D}"
    elif hi == 0xE800: t = f"CVXYL  {S},{D}"
    elif hi == 0xEC00: t = f"MOVX   {S},{D}"
    elif hi == 0xEE00: t = f"MOVY   {S},{D}"
    elif hi == 0xF000: t = f"PIXT   {S},*{D},XY"
    elif hi == 0xF200: t = f"PIXT   *{S},XY,{D}"
    elif hi == 0xF400: t = f"PIXT   *{S},XY,*{D},XY"
    elif hi == 0xF600: t = f"DRAV   {S},{D}"
    elif hi == 0xF800: t = f"PIXT   {S},*{D}"
    elif hi == 0xFA00: t = f"PIXT   *{S},{D}"
    elif hi == 0xFC00: t = f"PIXT   *{S},*{D}"
    if t is None:
        t = f"DW     {op:04X}h"
        pos = pc + 16
    return t, (pos - pc) // 16, info


def reglist(m, rev, f):
    regs = []
    for i in range(16):
        if rev:
            bit = (m >> (15 - i)) & 1
        else:
            bit = (m >> i) & 1
        if bit:
            regs.append(i)
    # compress runs
    out = []
    i = 0
    while i < len(regs):
        j = i
        while j + 1 < len(regs) and regs[j + 1] == regs[j] + 1:
            j += 1
        out.append(reg(regs[i], f) if i == j else (f"{reg(regs[i], f)}-{reg(regs[j], f)}" if j - i > 1 else f"{reg(regs[i], f)},{reg(regs[j], f)}"))
        i = j + 1
    return ",".join(out)


def listing(img, start, count=None, end=None):
    pc = start
    n = 0
    out = []
    while True:
        if count is not None and n >= count:
            break
        if end is not None and pc >= end:
            break
        t, nw, info = dis(img, pc)
        words = " ".join(f"{img.w(pc + 16 * i):04X}" for i in range(nw))
        out.append(f"{pc:08X}  {words:<24} {t}")
        pc += 16 * nw
        n += 1
    return out


def load_program(path_rom, size=0x100000):
    with open(path_rom, "rb") as f:
        d = f.read(size)
    return Image(d)


if __name__ == "__main__":
    import sys
    img = load_program(sys.argv[1])
    start = int(sys.argv[2], 16)
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    print("\n".join(listing(img, start, count=n)))
