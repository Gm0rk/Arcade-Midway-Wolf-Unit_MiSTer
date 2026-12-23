#!/usr/bin/env python3
"""
Checks the finishing move player's direct finishers (rtl/wunit_finish.sv)
against a model of it written here: every move of every MK3 / UMK3 MRA's
configuration (the sites the MRA carries, its flags) through sim/finish's
Vwunit_finish, frame for frame:
  - the inputs the player holds a frame, the patch going on at the move's
    frame limit word (the MRA's site) and off again, and the OSD messages;
  - the same with the winner on the other side;
  - the game taking the move 3 frames after the patch went on (-take 3): the
    player stops, the patch goes off, "entered" (a move without the take
    flag, the Mercy, plays to its end);
  - other writes to the game's RAM, even a 0 to the finishing move type
    (-noise 2): not the game taking the move;
  - the core reset while the patch is on (-reset 2): the patch goes off;
  - a move without a site (-nosite): the sequence plays as before, or in a
    set of direct finishers only "no such move" (told once in a FINISH HIM,
    not tried again in it);
  - the distance gate (Build 50): a direct move waits outside the window
    tools/finishing_moves.py's gate() gives (10 too close, 11 too far, each
    told once in a FINISH HIM) at its first and last distance, one pixel in
    and one out; a program stops, letting go of everything, when the winner
    walks out of the window (-walk) or FINISH HIM ends (-ends: message 4);
    the gate does not apply to a sequence typed for a move without a site, nor
    to a set whose MRA does not say its windows hold (config byte 15 bit 2: the
    sets measured in MAME, from Build 113 the hacks whose move conditions are
    their parent's (Juggernauts, Tournament Edition, WaveNet) and, from Build
    72, UMK3 Plus, whose windows
    (finishing_moves.py gate_plus()) are UMK3's with its Close moves ending at
    68 + 9 pixels); UMK3 Plus (config byte 15 bit 3) is also the set that
    tries a refused move again, in the window, and enters the Mercy whether or
    not the loser has won a round;
  - UMK3 Plus's own 8 moves (Build 74; table 3 in tools/finishing_moves.py,
    `plus_only_q` in the vh): the Plus MRA has their sites and they play like
    the rest, with their windows (Ermac's Animality is a Close move, ending at
    68); in every other MRA the player answers them with message 8, "no such
    move", as for a move the game does not have (they are not on the OSD
    there, but the bench picks them anyway);
  - the loser has won no round (Build 61, -wins 0): the Mercy waits for a later FINISH HIM (message
    14, once in each) and stays set; every other move plays as before;
  - arming (Build 54): the move picked before FINISH HIM (-fhat: set, message
    12, then played at the first frame of the FINISH HIM, or at the next one
    when this one ends: -ends, -again), picked at
    a winner out of the window who walks in later, picked for another fighter
    than the winner (message 5, once), cleared by the Clear line (-clear:
    message 13) while it waits and while it plays, set with no FINISH HIM
    running (-nofinish), the game not taking a move (message 9 and cleared;
    in UMK3 Plus, or a set whose windows do not hold, the player tries again
    until FINISH HIM is over), the move staying set when it stopped.

  check_direct.py [BENCH] [MRA_DIR] [SET,..]
  (defaults: sim/finish/obj_dir/Vwunit_finish, mra, all sets; SET: the setnames
  of the MRAs, e.g. umk3_test,umk3p_test)

Needs no ROMs: tools/finishing_moves.py --check-direct re-derives the sites
from the program ROMs and compares them with the MRAs' words.
"""

import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import finishing_moves as fm  # noqa: E402

LEAD = 10
SETTLE = 2          # Build 89: frames from READY to the next step
MAXF = 400          # frames a run goes on for at most (a set whose windows do not hold tries again until it is stopped)
INFO_OVER, INFO_NOT_HIS, INFO_ENTERED, INFO_NO_MOVE, INFO_NOT_TAKEN, INFO_NEAR, INFO_FAR, INFO_SET, INFO_CLEARED, INFO_ROUND = 4, 5, 6, 8, 9, 10, 11, 12, 13, 14


def verdict(window, dist):
    """0 the distance is inside the window, else the message"""
    lo, hi = window
    if dist < lo:
        return INFO_NEAR
    if hi != 511 and dist > hi:
        return INFO_FAR
    return 0


class Player:
    """the player at the grain of a running frame, as rtl/wunit_finish.sv has it"""

    def __init__(self, steps, site, only, right, p2, window, slot, dist, wrong, nowin=False, plus=False,
                 rd=False, chg=False):
        self.steps, self.site, self.only, self.right, self.p2 = steps, site, only, right, p2
        self.window, self.slot, self.dist, self.wrong, self.nowin = window, slot, dist, wrong, nowin
        self.plus = plus                  # UMK3 Plus: refused moves are tried again, the Mercy is always entered
        # Build 89: the MRA has the fighters' loops (rd); the loser stands dizzy, the winner stands
        # (set by play()); the winner has stood in this FINISH HIM; the program charges; the controls taken
        self.rd, self.chg = rd, chg
        self.dizzy = self.stance = self.seen = self.take = False
        self.armed = self.run = self.on = self.fp_en = self.watch = False
        self.fh = False
        self.left = self.pc = self.held = self.tapm = 0
        self.t_on = self.t_off = 4
        self.told_not = self.told_near = self.told_far = self.told_none = self.told_round = False
        self.out = []

    def bad_window(self):
        """a direct move in a set whose windows hold: 0 inside, else the message"""
        return verdict(self.window, self.dist) if self.site is not None and self.window else 0

    def say(self, n):
        self.out.append("info %d" % n)

    def fh_start(self):
        self.fh = True

    def fh_end(self):
        self.fh = False
        self.seen = False
        self.told_not = self.told_near = self.told_far = self.told_none = self.told_round = False

    def pick(self):
        self.armed = True
        self.told_not = self.told_near = self.told_far = self.told_none = self.told_round = False
        if not self.fh:
            self.say(INFO_SET)
        self.evaluate()

    def clear(self):
        if self.fp_en:
            self.out.append("patch off")
        self.run = self.fp_en = self.on = False
        self.held = self.tapm = 0
        if self.armed:
            self.say(INFO_CLEARED)
        self.armed = False

    def tell_window(self, bad):
        near = bad == INFO_NEAR
        if not (self.told_near if near else self.told_far):
            self.say(bad)
        if near:
            self.told_near = True
        else:
            self.told_far = True

    def looks(self):
        """what the player keeps of the fighters' processes (the winner has stood in this FINISH HIM)"""
        if self.fh and self.stance:
            self.seen = True

    def evaluate(self):
        """a FINISH HIM with a winner: the set move, if it is this fighter's"""
        self.looks()
        if not (self.armed and self.fh and not self.told_none):
            return
        if self.wrong and self.slot != 6:
            if not self.told_not:
                self.say(INFO_NOT_HIS)
            self.told_not = True
            return
        if self.slot == 6 and self.nowin and self.window and not self.plus:
            # Build 61: the Mercy waits for a FINISH HIM in which the loser has won a round
            if not self.told_round:
                self.say(INFO_ROUND)
            self.told_round = True
            return
        if self.chg:
            # a charge waits for the winner to have stood in this FINISH HIM
            if self.rd and not self.seen:
                return
        else:
            # any other move for the loser to stand dizzy, then for the winner to be in the window
            if self.rd and not self.dizzy:
                return
            bad = self.bad_window()
            if bad:
                self.tell_window(bad)
                return
        self.run = True
        self.take = not self.chg
        self.left = LEAD if self.site is not None else LEAD - 1
        self.pc = 0
        self.on = False
        self.held = self.tapm = 0
        self.t_on = self.t_off = 4
        self.fp_en = False
        self.watch = False

    def press(self):
        if not self.run:
            return "0000 0000"
        m = self.held | self.tapm
        bit = lambda n: (m >> n) & 1
        r_on = bit(7) if self.right else bit(6)
        l_on = bit(6) if self.right else bit(7)
        pad0 = bit(9) | bit(8) << 1 | l_on << 2 | r_on << 3 | bit(5) << 4 | bit(1) << 5 | bit(3) << 6
        pad1 = bit(4) | bit(2) << 1 | bit(0) << 2
        if self.p2:
            return "%04X %04X" % (pad0 << 8, pad1 << 4)
        return "%04X %04X" % (pad0, pad1)

    def frame(self):
        """a running frame"""
        ev = self.out
        self.looks()
        if not self.run:
            self.evaluate()
            return
        bad = 0 if self.fh else INFO_OVER
        if self.fh and self.take:
            bad = self.bad_window()
        if bad:
            # FINISH HIM is over, or the winner has left the window: the program stops, the move stays set
            self.run = False
            self.held = self.tapm = 0
            if self.fp_en:
                self.fp_en = False
                ev.append("patch off")
            if bad == INFO_OVER:
                self.say(bad)
            else:
                self.tell_window(bad)
        elif self.left > 1:
            self.left -= 1
        elif self.on:
            self.on = False
            self.tapm = 0
            self.left = self.t_off
        else:
            step = self.steps[self.pc]
            self.pc += 1
            op, arg = step >> 13, step & 0x3FF
            if op == fm.OP_TAP:
                self.on = True
                self.tapm = arg
                self.left = self.t_on
            elif op == fm.OP_HOLD:
                self.held |= arg
                self.left = self.t_off
            elif op == fm.OP_REL:
                self.held &= ~arg
                self.left = self.t_off
            elif op == fm.OP_WAIT:
                self.left = step & 0xFF
            elif op == fm.OP_TIME:
                self.t_on, self.t_off = (step >> 4) & 15, step & 15
                self.left = 1
            elif op == fm.OP_READY:
                # Build 89: the loser dizzy and the winner in the window: the controls are taken; then the
                # winner standing (or holding Block): on SETTLE frames later; else looked at again next frame
                self.left = 1
                dz = not self.rd or self.dizzy
                bad = self.bad_window()
                if not (dz and not bad):
                    self.pc -= 1
                    if dz:
                        self.tell_window(bad)
                elif not self.take or not (not self.rd or self.stance or self.held & 2):
                    self.pc -= 1
                    self.take = True
                else:
                    self.left = SETTLE
            elif op == fm.OP_DIRECT:
                self.left = 1
                if self.site is not None:
                    self.fp_en = True
                    ev.append("patch on %05X" % self.site)
                    self.watch = bool(step >> 8 & 1)
                elif self.only:
                    # no such move in a set of direct finishers only: told once, not tried again
                    self.run = False
                    if not self.told_none:
                        self.say(INFO_NO_MOVE)
                    self.told_none = True
                else:
                    self.pc += (step & 0xFF)
            else:
                self.run = False
                self.held = 0
                was_on = self.fp_en
                if self.fp_en:
                    self.fp_en = False
                    ev.append("patch off")
                if was_on and self.watch:
                    # a direct move the game did not take: gone, unless the set's windows are not
                    # measured (UMK3 Plus, or the gate off): then it is tried again
                    if self.window and not self.plus:
                        self.armed = False
                        self.say(INFO_NOT_TAKEN)
                else:
                    self.armed = False
                    self.say(INFO_ENTERED)


def play(steps, site, only, right, p2, slot=0, take=None, rst=None, window=None, dist=100, ends=None, walk=None,
         fhat=None, wait=0, clear=None, wrong=False, finish=True, maxf=MAXF, again=None, nowin=False, plus=False,
         rd=False, chg=False, dizzy=0, stance=0):
    """the player's output lines (as Vwunit_finish prints them with -cfg) for the program `steps`;
    site: the frame limit word or None; window: the move's distances (applies to a direct move
    only, None: the MRA's windows do not hold), dist: where the winner stands, ends: FINISH HIM
    ends after that many frames, walk: (frames, distance) the winner walks to, fhat: the move is
    picked first and FINISH HIM starts that many frames later, wait: idle frames to go on for,
    clear: the Clear line is used after that many frames, wrong: the winner is not the picked
    fighter, finish: FINISH HIM is running at the pick, nowin: the loser has won no round
    (the Mercy waits, message 14), plus: UMK3 Plus; rd: the MRA has the fighters' loops (Build 89),
    chg: the program charges, dizzy / stance: the frame the loser stands dizzy / the winner stands
    from (0: from the start)"""
    P = Player(steps, site, only, right, p2, window, slot, dist, wrong, nowin, plus, rd, chg)
    P.dizzy, P.stance = dizzy <= 0, stance <= 0
    out = P.out
    if fhat is None and finish:
        P.fh_start()
    P.pick()
    if fhat is not None and finish:
        P.fh_start()
    frames = idle = 0
    pf = -1
    taken = False
    while (P.run or idle < wait) and frames < maxf:
        P.frame()
        out.append(P.press())
        frames += 1
        idle = 0 if P.run else idle + 1
        if clear is not None and frames == clear:
            P.clear()
        if ends is not None and frames == ends:
            P.fh_end()
        if ends is not None and again is not None and frames == ends + again:
            P.fh_start()
        if walk is not None and frames == walk[0]:
            P.dist = walk[1]
        if dizzy > 0 and frames == dizzy:
            P.dizzy = True
        if stance > 0 and frames == stance:
            P.stance = True
        if P.fp_en and pf < 0:
            pf = 0
        elif pf >= 0 and P.fp_en:
            pf += 1
        if P.run and rst is not None and pf == rst and not taken:
            taken = True
            if P.fp_en:
                out.append("patch off")
            out.append("reset")
            P.run = P.fp_en = P.armed = False
        if P.run and take is not None and pf == take and not taken:
            taken = True
            out.append("take")
            if P.watch and P.fp_en:
                P.run = P.fp_en = P.armed = False
                P.held = P.tapm = 0
                out.append("patch off")
                out.append("info %d" % INFO_ENTERED)
    out.append("end busy=%d press %s patch %d armed %d" % (P.run, P.press(), P.fp_en, P.armed))
    return out


def configs(mra_dir):
    for root, _, files in os.walk(mra_dir):
        for f in sorted(files):
            if not f.endswith(".mra"):
                continue
            d = open(os.path.join(root, f), "rb").read().decode("utf-8")
            m = re.search(r"<setname>([^<]*)</setname>", d)
            if not m or not re.match(r"(u?mk3\w*)_test$", m.group(1)):
                continue
            c = re.search(r'<rom index="1">\s*<part>([0-9A-F ]+)</part>', d)
            cfg = bytes.fromhex(c.group(1).replace(" ", ""))
            yield m.group(1), ("umk3" if m.group(1).startswith("umk3") else "mk3"), cfg


def run_bench(bench, cfgfile, fam, c, s, left, extra, opt=None):
    if opt is None:
        opt = fm.OPT_ORDER[fam].index(c)
    args = [bench, "-cfg", cfgfile, "-opt", str(opt), "-char", str(c), "-slot", str(s)]
    args += (["-umk3"] if fam == "umk3" else []) + (["-left", "-winner", "2"] if left else []) + extra
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout.split("\n")


def main():
    bench = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "obj_dir", "Vwunit_finish")
    mra_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "mra")
    only_sets = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    progs, dirs = fm.core_programs(), fm.core_directs()
    runs = bad = 0
    sets = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, fam, cfg in configs(mra_dir):
            if only_sets and name not in only_sets:
                continue
            if cfg[14] == 0:
                # Build 106: a set with no finishing move table (Mortal Kombat Trilogy,
                # Build 102: its OSD hides the page, and its config is written as a
                # first part and a repeat): nothing to play
                continue
            sets += 1
            assert len(cfg) in (1056, 1064), (name, len(cfg))
            rd = len(cfg) == 1064 and any(cfg[1056:1062])      # Build 89: the fighters' loops
            t = cfg[14]
            got = fm.parse_direct(cfg[15:])
            sites, only = got if got else ({}, False)
            cfgfile = os.path.join(tmp, name + ".bin")
            open(cfgfile, "wb").write(cfg)
            n_site = n_nosite = 0
            plus = bool(cfg[15] & fm.FLAG_PLUS)
            # UMK3 Plus also has 8 moves of its own (table 3, Build 74), direct only
            moves = [(k, v, t) for k, v in sorted(progs[t].items())] + \
                    ([(k, v, 3) for k, v in sorted(progs[3].items())] if plus else [])
            for (c, s), legacy, tt in moves:
                if c >= fm.NCHAR[fam]:
                    continue
                steps = fm.full_steps(legacy, dirs[tt][(c, s)], s != fm.MERCY)
                site = sites.get((c, s))
                n_site += site is not None
                n_nosite += site is None
                wnd = fm.gate_plus(tt, c, s) if plus else fm.gate(tt, c, s)
                window = wnd if cfg[15] & fm.FLAG_GATE else None     # the MRA says whether the windows hold
                lo, hi = wnd
                mid = (max(lo, 30) + min(hi, 310)) // 2
                out_d = lo - 1 if lo > 0 else hi + 1 if hi != 511 else None      # a distance outside the window
                # a case: (bench options, model options, site is taken away)
                cases = []
                chg = fm.charges(dirs[tt][(c, s)])
                def case(extra, nosite=False, **kw):
                    kw.setdefault("dist", mid)
                    kw["plus"] = plus
                    kw["rd"] = rd and "-noready" not in extra
                    kw["chg"] = chg
                    cases.append((extra + ["-dist", str(kw["dist"]), "-maxf", str(MAXF)], nosite, kw))
                # the move picked with FINISH HIM running
                for extra, take, rst, nosite in (([], None, None, False), (["-take", "3"], 3, None, False),
                                                 (["-reset", "2"], None, 2, False), (["-noise", "2"], None, None, False),
                                                 (["-nosite"], None, None, True)):
                    # a typed sequence is not gated: stand outside the window if there is one
                    d = (out_d if out_d is not None else mid) if nosite else mid
                    case(extra, nosite, take=take, rst=rst, dist=d)
                # the window's edges: one pixel in, one out
                for d in ([lo - 1, lo] if lo > 0 else []) + ([hi, hi + 1] if hi != 511 else []):
                    case([], dist=d)
                # FINISH HIM ends while the program plays (a direct move, and a typed one)
                for f in (5, 40):
                    case(["-ends", str(f)], ends=f)
                    if site is not None:
                        case(["-ends", str(f), "-nosite"], True, ends=f)
                # the winner walks out of the window, or to another distance in it
                for f, d in ((12, hi + 1 if hi != 511 else None), (12, lo - 1 if lo > 0 else None),
                             (12, max(lo, 30)), (30, min(hi, 310))):
                    if d is not None:
                        case(["-walk", str(f), str(d)], walk=(f, d))
                if window:
                    # the gate off (a set whose windows do not hold): any distance is entered
                    case(["-nogate"], dist=out_d if out_d is not None else mid)
                # arming: the move set first, FINISH HIM starting later
                case(["-fhat", "3", "-wait", "3"], fhat=3, wait=3)
                case(["-fhat", "3", "-wait", "3", "-take", "3"], fhat=3, wait=3, take=3)
                case(["-fhat", "3", "-wait", "3", "-ends", "40"], fhat=3, wait=3, ends=40)
                case(["-nofinish", "-wait", "3"], finish=False, wait=3)
                # Build 61: the loser has won no round (a 2-0 match): the Mercy waits (message 14, once in a
                # FINISH HIM, told again in the next, the move stays set), every other move plays
                case(["-wins", "0", "-wait", "3"], nowin=True, wait=3)
                case(["-wins", "0", "-fhat", "3", "-wait", "3"], nowin=True, fhat=3, wait=3)
                case(["-wins", "0", "-wait", "12", "-ends", "4", "-again", "5"], nowin=True, wait=12, ends=4, again=5)
                case(["-wins", "0", "-wait", "6", "-clear", "3"], nowin=True, wait=6, clear=3)
                if window:
                    # a set with the gate off keeps entering the Mercy (UMK3 Plus does with it on: the cases above)
                    case(["-wins", "0", "-nogate"], nowin=True)
                if out_d is not None:
                    # at a winner out of the window who walks in after a while, or never
                    case(["-fhat", "2", "-wait", "3", "-walk", "8", str(mid)], fhat=2, wait=3, walk=(8, mid), dist=out_d)
                    case(["-wait", "12", "-walk", "9", str(mid)], wait=12, walk=(9, mid), dist=out_d)
                    case(["-wait", "6", "-clear", "3"], wait=6, clear=3, dist=out_d)
                    case(["-wait", "8", "-ends", "4"], wait=8, ends=4, dist=out_d)
                    # the next FINISH HIM: told again, and played if the winner is in the window then
                    case(["-wait", "12", "-ends", "4", "-again", "5", "-walk", "7", str(mid)], wait=12, ends=4, again=5, walk=(7, mid), dist=out_d)
                    case(["-wait", "12", "-ends", "4", "-again", "5"], wait=12, ends=4, again=5, dist=out_d)
                # cleared while the program plays, and while it waits
                case(["-clear", "14", "-wait", "3"], clear=14, wait=3)
                case(["-fhat", "2", "-clear", "3", "-wait", "3"], fhat=2, clear=3, wait=3)
                case(["-nofinish", "-clear", "2", "-wait", "4"], finish=False, clear=2, wait=4)
                # the game does not take the move: gone, or (UMK3 Plus, the gate off) tried again until FINISH HIM is over
                case(["-wait", "3", "-ends", "100"], wait=3, ends=100)
                # FINISH HIM ends while the program plays or the move waits; the next one plays it
                case(["-wait", "12", "-ends", "5", "-again", "6"], wait=12, ends=5, again=6)
                case(["-wait", "50", "-ends", "40", "-again", "8"], wait=50, ends=40, again=8)
                case(["-fhat", "2", "-wait", "3", "-ends", "100", "-take", "30"], fhat=2, wait=3, ends=100, take=30)
                # Build 89: the fighters' processes. The loser knocked back for a while, the winner getting
                # over the last hit for a while (a charge waits for that, then holds its button), both;
                # an MRA without the loops (as before)
                # (-wait: the frames go on while the move waits)
                case(["-dizzy", "30", "-wait", "35"], dizzy=30, wait=35)
                case(["-stance", "25", "-wait", "30"], stance=25, wait=30)
                case(["-dizzy", "40", "-stance", "15", "-wait", "45"], dizzy=40, stance=15, wait=45)
                case(["-dizzy", "90", "-stance", "35", "-take", "50", "-wait", "95"], dizzy=90, stance=35, take=50, wait=95)
                case(["-dizzy", "20", "-ends", "60", "-wait", "25"], dizzy=20, ends=60, wait=25)
                case(["-noready", "-dizzy", "30", "-stance", "25", "-wait", "35"], dizzy=30, stance=25, wait=35)
                case(["-dizzy", "30", "-nosite", "-wait", "35"], True, dizzy=30, wait=35)
                if out_d is not None:
                    # knocked back, the winner out of the window and walking in later (a charge holds its
                    # button meanwhile, the player walking); the winner never there
                    case(["-dizzy", "30", "-stance", "10", "-walk", "60", str(mid), "-wait", "65"],
                         dizzy=30, stance=10, walk=(60, mid), wait=65, dist=out_d)
                    case(["-dizzy", "30", "-stance", "10", "-wait", "8", "-ends", "120"],
                         dizzy=30, stance=10, wait=8, ends=120, dist=out_d)
                for left in (False, True):
                    for extra, nosite, kw in cases:
                        if nosite and site is None:
                            continue
                        use_window = None if "-nogate" in extra else window
                        want = play(steps, None if nosite else site, only, not left, left, slot=s, window=use_window, **kw)
                        have = [l for l in run_bench(bench, cfgfile, fam, c, s, left, extra) if l]
                        runs += 1
                        if want != have:
                            bad += 1
                            if bad <= 6:
                                i = next((i for i in range(min(len(want), len(have))) if want[i] != have[i]), min(len(want), len(have)))
                                print(f"MISMATCH {name} {fm.CHARS[c]} {fm.SLOTS[s]} left={left} {extra}: line {i}: "
                                      f"model {want[i:i + 2]} bench {have[i:i + 2]}")
                # a pick for another fighter than the winner's: waits (message 5, once); the Mercy is the winner's own
                # and plays
                if True:
                    n = fm.NCHAR[fam]
                    other = (fm.OPT_ORDER[fam].index(c) + 1) % n
                    for left in (False, True):
                        for extra, kw in ((["-wait", "4"], dict(wait=4)),
                                          (["-fhat", "2", "-wait", "4"], dict(fhat=2, wait=4)),
                                          (["-wait", "4", "-clear", "2"], dict(wait=4, clear=2))):
                            extra = extra + ["-dist", str(mid), "-maxf", str(MAXF)]
                            want = play(steps, site, only, not left, left, slot=s, window=window, wrong=True, dist=mid, plus=plus,
                                        rd=rd, chg=chg, **kw)
                            have = [l for l in run_bench(bench, cfgfile, fam, c, s, left, extra, other) if l]
                            runs += 1
                            if want != have:
                                bad += 1
                                if bad <= 6:
                                    i = next((i for i in range(min(len(want), len(have))) if want[i] != have[i]), min(len(want), len(have)))
                                    print(f"MISMATCH {name} {fm.CHARS[c]} {fm.SLOTS[s]} left={left} {extra} other: line {i}: "
                                          f"model {want[i:i + 2]} bench {have[i:i + 2]}")
            if not plus and fam == "umk3":
                # UMK3 Plus's own moves in a set that is not Plus: no such move, as for a move no table
                # has (Smoke's Animality), whichever way it is picked
                none = (fm.CHARS.index("Smoke"), 3)
                assert none not in progs[t] and none not in progs[3]
                for c, s in sorted(progs[3]):
                    for left in (False, True):
                        for extra in (["-wait", "4"], ["-fhat", "2", "-wait", "4"], ["-wait", "4", "-clear", "2"],
                                      ["-nofinish", "-wait", "4"]):
                            extra = extra + ["-dist", "100", "-maxf", str(MAXF)]
                            want = [l for l in run_bench(bench, cfgfile, fam, none[0], none[1], left, extra) if l]
                            have = [l for l in run_bench(bench, cfgfile, fam, c, s, left, extra) if l]
                            runs += 1
                            if want != have or ("-nofinish" not in extra and "info 8" not in have):
                                bad += 1
                                if bad <= 6:
                                    print(f"MISMATCH {name} {fm.CHARS[c]} {fm.SLOTS[s]} left={left} {extra}: a move only "
                                          f"UMK3 Plus has: {have[:3]}, a move no table has: {want[:3]}")
            print(f"{name:14s} table {t} flags {cfg[15]}: {n_site} moves with a site, {n_nosite} without")
    print(f"{sets} MRAs, {runs} runs, {bad} mismatches")
    sys.exit(1 if bad or not sets else 0)


if __name__ == "__main__":
    main()
