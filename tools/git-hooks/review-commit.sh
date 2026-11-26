#!/bin/bash
# Review one commit with a fresh Claude session (read-only tools) and store the verdict outside the work tree.
# usage: review-commit.sh <commit>   (run by post-commit in the background; also safe to run by hand)
set -u
C=$(git rev-parse --verify "$1^{commit}") || exit 1
D=$(git rev-parse --git-common-dir)/commit-reviews; mkdir -p "$D"
OUT=$D/$C.md; TMP=$OUT.tmp.$$
MODEL=${DOCS_REVIEW_MODEL:-sonnet}; LIMIT=${DOCS_REVIEW_TIMEOUT:-900}
MECH=$(python3 "$(git rev-parse --show-toplevel)/tools/git-hooks/commit-mech-check.py" "$C" 2>&1 | head -80)
PROMPT="You are an independent reviewer with a fresh context. Review ONLY commit $C of this documentation repository ($(git log -1 --format=%s "$C")). First read development/internal/commit-review.md: it is the complete review standard (rules B1-B7 block, W1-W9 only warn, what is out of scope, the output format and the verdict rule). Apply it exactly; do not invent other blocking criteria. Use read-only git commands (git show $C, git diff $C^ $C) and read files for context; read CONTRIBUTING.md and AGENTS.md only if a rule needs them. A mechanical pre-check produced the candidates below: open each one and confirm it before reporting it as a blocker; they are candidates, not conclusions.

$MECH

If any tool call is refused, quote the exact command and the exact refusal text in one line starting with 'TOOL-REFUSED:' before the verdict, and do not guess what the refused command would have shown. Output one line per finding as '[rule id] file:line - what is wrong - a concrete wrong result'. The LAST line must be exactly 'VERDICT: PASS' (no B finding confirmed) or 'VERDICT: FAIL' (at least one B finding confirmed)."
{ echo "# review of $C"; echo "subject: $(git log -1 --format=%s "$C")"; echo "reviewer: claude -p --model $MODEL, $(date -u +%FT%TZ)"; echo; } > "$TMP"
if timeout "$LIMIT" claude -p --model "$MODEL" --permission-mode dontAsk \
     --allowedTools "Read,Grep,Glob,Bash(git show:*),Bash(git diff:*),Bash(git log:*),Bash(git blame:*)" \
     <<<"$PROMPT" >> "$TMP" 2>>"$TMP.err" && tail -n 1 "$TMP" | grep -qE '^VERDICT: (PASS|FAIL)$'; then :
else echo; echo "reviewer did not finish (exit or missing verdict); see $OUT.err" >> "$TMP"; echo "VERDICT: ERROR" >> "$TMP"; fi
mv "$TMP" "$OUT"; [ -s "$TMP.err" ] && mv "$TMP.err" "$OUT.err" || rm -f "$TMP.err"
