#!/usr/bin/env python3
"""Fold the N60/N70/N73 RESET resolution into C02 (ara-ls20/logic/claims.md).
Performs exactly the reconciliation the C02 comments request. Aborts unless
every anchor matches exactly once."""
import re, pathlib, sys

p = pathlib.Path("logic/claims.md")
t = p.read_text()

def sub1(pat, new, t, flags=0):
    hits = re.findall(pat, t, flags)
    assert len(hits) == 1, f"anchor matched {len(hits)}x: {pat[:70]!r}"
    return re.sub(pat, lambda m: new, t, count=1, flags=flags)

# 1) Conditions: replace the stale whole-game-restart clause
old_cond = re.escape(
"""RESET does NOT
  merely refresh the budget: it restarts the WHOLE GAME to Level 1, discarding completed levels
  (corrected this session — N41); a death-respawn (not RESET) is what refills the budget mid-level."""
)
new_cond = """RESET is
  LEVEL-LOCAL: it refreshes only the current level (block→level start, panel→baseline, %%→12,
  budget→42, X-boxes restored) and KEEPS `levels_completed` — confirmed repeatedly on L6 (N60/N70)
  and L7 (N73, incl. a RESET taken at %%=4 restoring full lives); the earlier whole-game-restart
  reading (N41) is attributed to a stale desync. A death-respawn (not only RESET) also refills the
  budget mid-level. Untested boundary: RESET on L1–L5 (both confirming instances are L6/L7; the
  single conflicting L4-era instance is the suspected desync itself)."""
t = sub1(old_cond, new_cond, t)

# 2) Sources: swap the N41 grounding for the N73/N60 groundings (verbatim quotes)
old_src = re.escape(
"reset-full-game ← trace/exploration_tree.yaml:N41 «A RESET dropped levels_completed 3->0 ... "
"RESET restarts the ENTIRE game at Level 1» [result]"
)
new_src = (
"reset-level-local-l7 ← trace/exploration_tree.yaml:N73 «play.py send RESET refreshes the level "
"(block->(3,3), panel baseline, %%->12, budget->42, all 6 X-boxes restored) and KEEPS "
"levels_completed=6 — no drop to L1» [result]; reset-level-local-l6 ← "
"trace/exploration_tree.yaml:N60 «RESTARTED ONLY THE CURRENT LEVEL ... levels_completed STAYED 5 "
"(L1-L5 progress preserved, no replay needed)» [result]"
)
t = sub1(old_src, new_src, t)

# 3) Proof: recontextualize the count-214 event as the suspected desync
t = sub1(r"harness\.log RESET at count 214 dropped levels_completed 3(?:→|->)0",
         "level-local RESETs used repeatedly on L6/L7 (trace/_l6plus_raw.md, trace/_l7_raw.md); "
         "the lone count-214 whole-game drop (harness.log, the N41 event) is the suspected desync",
         t)

# 4) Last revised
t = sub1(re.escape("- **Last revised**: 2026-06-29 (2026-06-29_001#5)"),
         "- **Last revised**: 2026-07-18 (external PR: fold the N60/N70/N73 RESET resolution into Conditions)",
         t)

# 5) Collapse the two POSSIBLE CONTRADICTION comments into one RESOLVED note (house style per C12)
resolved = """<!-- CONTRADICTION RESOLVED 2026-07-18 (external PR, adjudicating per N73): supersedes the N41
     "RESET restarts the WHOLE game" reading. Per-level refresh held repeatedly+reliably on L6
     (N60/N70) and L7 (N73, incl. a RESET taken at %%=4 restoring full lives); the single
     conflicting instance (harness.log count 214, the N41 event) is attributed to a stale desync.
     N41's other finding (X-boxes are single-use per level) is UNAFFECTED. logic/problem.md and the
     L6/L7 recipes already carried the level-local reading ("RESET is LEVEL-LOCAL"); this fold-in
     removes the last stale copy in logic/. Operational consequence: RESET-before-%%=0 gives
     unlimited safe per-level retries. -->"""
t = sub1(r"<!-- 2026-06-29 \(#10, N60\): POSSIBLE CONTRADICTION.*?safe retries via RESET-before-%%=0\. -->",
         resolved, t, flags=re.DOTALL)

p.write_text(t)
print("patch_ls20: all 5 edits applied cleanly")
