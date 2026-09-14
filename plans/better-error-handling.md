# Better Error Handling

## What triggered this

Emotion Concepts run (2026-04-22) crashed with
`expected string or bytes-like object, got 'NoneType'`. Diagnosis buried in that
cryptic error: Gemini 3.1 Pro Preview returned `content: null` for Agents 2 and 3,
likely content filtering (paper quotes emotion-laden prompts). Three things
made this harder than it needed to be:

1. We had no record of the actual API response (finish_reason, safety_ratings,
   usage) — had to guess.
2. Null content message said "Likely cause: prompt too large or content filtered"
   — misleading guess; the paper was only 75K tokens, nowhere near any limit.
3. One agent failing aborted the whole pipeline. Agents 1, 4, 5, 6 completed
   successfully but their work was thrown away when synthesis couldn't run.

## Fix scope

Three concrete changes. No architectural shifts. No scouts, no splits, no new
agents. Just better diagnostics and graceful degradation.

### 1. Dump full API response on failure

When a provider returns null content (or any API-level failure), write the full
response body to `results/{paper_id}/api_errors/agent_{N}_{timestamp}.json`.
Include: `finish_reason`, `native_finish_reason`, `safety_ratings`, `usage`,
model name, prompt size, agent number.

Purpose: next time this happens, user can open one file and see exactly why.
No more guessing between "content filter", "token cap", "preview flakiness".

### 2. Null-content guards for all providers

`call_openrouter` already raises `ValueError` on null. `call_anthropic`,
`call_openai`, and `call_gemini` index into the response assuming success,
which produces the same cryptic `NoneType` crash but from a different line.
Add matching guards that dump and raise clearly.

Also remove "Likely cause: prompt too large or content filtered" from the
error message — it's a guess that misled diagnosis last time. State facts
(finish_reason, response dump path), not theories.

### 3. Graceful degradation — one agent failure ≠ pipeline abort

Currently in `run_agents_parallel` / `run_agents_sequential`, a per-agent
exception calls `state.mark_failed()` and re-raises, killing the pipeline.
Change: catch per-agent failures, mark that agent as failed in state,
continue with the rest.

Agent 7 (synthesis) already handles `[Agent skipped]` markers — extend to
`[Agent N FAILED: short reason]`. Synthesis proceeds with partial data.
Exit code is nonzero at end if any agent failed, so CI/automation still knows.

This is the biggest practical win: a content filter on one agent no longer
wastes the work of four others.

## Out of scope

- Auto-retry on different model when content filter hit (speculative, needs
  config)
- Structured error taxonomy beyond the dump file (overkill for current scale)
- Retry count increase (current 3 retries is fine — content filter won't fix
  itself on retry)
