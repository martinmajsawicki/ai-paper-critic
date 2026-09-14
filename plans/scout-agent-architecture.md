# Scout Agent Architecture

## Problem This Solves

Scientific papers scatter methodology, prompts, benchmarks, and other domain-relevant
content across sections — intro, appendices, footnotes, results discussions. The current
system passes the full paper text to every agent, causing two problems:

1. **Context overflow** — large PDFs (50MB+) produce prompts too big for the model,
   which returns `content: null` instead of raising an HTTP error (confirmed failure
   mode from Emotion Concepts paper run, 2026-04-22).
2. **Noise** — each agent has to parse hundreds of thousands of characters to find
   the few passages relevant to its lens.

Section routing (give each agent only its named section) was considered but rejected
because important content is routinely scattered and a rigid section split loses it.

---

## Core Idea

Split every analysis agent into two passes:

**Scout** — reads the full paper, extracts all passages relevant to one analytical lens.
Simple task: locate and copy, not analyze.

**Main agent** — receives the scout's focused dossier + Agent 0 summary + the primary
section. Analyzes deeply without having to scan.

This mirrors how a human researcher works: a RA skims and flags, the expert reads the
flagged dossier.

---

## Architecture

```
Agent 0 ──────────────────────────────────────────────► Summary + routing
                 │
                 ▼
         Scouts 1-6 (parallel) ─────────────────────► Per-agent extracts
                                    │
                                    ▼
                            Main agents 1-6 (parallel) ─► Analysis outputs
                                                   │
                                                   ▼
                                              Agent 7 ─► Synthesis
```

Three phases instead of two. Scouts and main agents each run in parallel within
their phase. Total latency roughly doubles; cost roughly doubles. Both acceptable.

---

## What Each Scout Extracts

| Scout | Looks for |
|-------|-----------|
| Scout 1 (Methodology) | Design choices, hyperparameters, training procedures, preprocessing decisions, architecture variants — anywhere in the paper including appendices and footnotes |
| Scout 2 (Prompts) | Any prompt text, instruction formatting, few-shot examples, system messages, task descriptions — often buried in appendices |
| Scout 3 (Benchmarks) | Evaluation metrics, dataset descriptions, ablation tables, baseline comparisons, evaluation protocol details |
| Scout 4 (Safety) | Failure mode mentions, ethical considerations, bias acknowledgements, limitations, misuse risks |
| Scout 5 (Reproducibility) | Compute requirements, random seeds, code/data availability links, implementation details, dataset access conditions |
| Scout 6 (Conclusions) | Claims, extrapolations beyond evidence, stated limitations, future work hints, hedging language |

---

## What Main Agents Receive

Current (full paper passed to every agent):
```
[system prompt]
[Agent 0 full output ~21K chars]
[full paper text ~300K chars]   ← problem
```

After scout architecture:
```
[system prompt]
[Agent 0 summary ~2K chars]
[Scout extract — consolidated scattered passages ~10-20K chars]
[Primary section verbatim ~5-10K chars]
```

Estimated prompt reduction: 80–90% for large papers. Better signal, not just smaller size.

---

## Implementation Plan

### New files

- `agents/scout_1_methodology.md` — scout system prompt for methodology extraction
- `agents/scout_2_prompts.md`
- `agents/scout_3_benchmarks.md`
- `agents/scout_4_safety.md`
- `agents/scout_5_reproducibility.md`
- `agents/scout_6_conclusions.md`

Scout prompts are intentionally short and simple: "find and copy relevant passages,
preserve exact wording, note location (section name/page area) for each extract."

### Orchestrator changes (`orchestrator.py`)

1. Add Phase 1.5: `run_scouts_parallel(agents_to_run, paper_content, ...)`
   - Chunks paper once (paragraph-aware split + overlap) → `List[str]`
   - For each scout × each chunk, submit a task to the thread pool (flat fan-out,
     not nested) — maximizes parallelism
   - Concatenate + dedupe extracts per scout
   - Returns `scout_outputs: Dict[int, str]`

2. Modify `run_single_agent` to accept `scout_output: Optional[str]`
   - Passed as additional context block between Agent 0 summary and primary section

3. Modify `create_agent_task_prompt` to include scout extract when available:
   ```
   [agent system prompt]
   [ORCHESTRATOR CONTEXT — Agent 0 summary]
   [SCOUT EXTRACT — scattered relevant passages]  ← new
   [PAPER PRIMARY SECTION]                         ← new: extracted section, not full paper
   ```

4. Agent 0 output needs to include per-agent primary section text (currently mentions
   file names like `paper_methods.txt` but never creates them — fix this by having
   Agent 0 output sections inline in its JSON response).

### Config changes (`config.yaml`)

```yaml
agents:
  use_scouts: true              # enable/disable scout phase
  scout_model: "google/gemini-2.5-flash"  # SYSTEM MODEL — not user-selectable (see below)
  scout_chunk_chars: 200000     # target chunk size (well under 1M for Flash)
  scout_chunk_overlap: 4000     # char overlap between adjacent chunks
```

### `scout_model` is a system model, not user-selectable

The model the user picks in `cli.py` applies to **main agents only** (Agent 0, 1–6, 7).
Scouts always run on `scout_model` from `config.yaml`.

Rationale:

- Scout task is mechanical (locate and copy verbatim). Model quality barely affects
  output — 1M context window and low per-token cost are what matter.
- Exposing `scout_model` in the CLI would clutter the UX with a choice that doesn't
  change analytical quality.
- Keep `scout_model` as a developer/debug lever in `config.yaml` only. No CLI flag,
  no interactive prompt.

Implementation: `cli.py` does not read or display `scout_model`. `orchestrator.py`
reads it directly from `config.yaml` when dispatching scouts.

---

## Scout Chunking (resolves the context-limit risk)

Scouts only locate and copy — they don't interpret. That means chunks are
**independent**: no cross-chunk context, no state to pass between calls, no ordering
requirement. This is the property that makes chunking safe here but not for main agents.

Flow per scout:

```
paper → split into chunks → scout runs on each chunk in parallel
      → orchestrator concatenates extracts → pass to main agent
```

### Chunking algorithm

Implemented in `utils.py` as `chunk_paper_for_scouts(text, target_chars, overlap_chars) -> List[Chunk]`
where `Chunk = {text: str, start_char: int, end_char: int, section_hint: Optional[str]}`.

**Boundary hierarchy** (try each in order, fall back to next):

1. **Section headers** — regex for common patterns: `^\d+\.?\s+[A-Z]`, `^[A-Z][A-Z\s]{3,}$`,
   markdown `##`, `\n\nAbstract\n`, `\n\nReferences\n`, etc. Preferred split point.
2. **Paragraph breaks** — `\n\n` or `\n\s*\n`. Used when no section header is within
   ±20% of target size.
3. **Sentence breaks** — `[.!?]\s+[A-Z]`. Last-resort fallback; never split mid-sentence.

**Sizing policy**:

- Target: `scout_chunk_chars` (default 200K for Gemini Flash — fits easily in 1M ctx
  with room for system prompt + output)
- Walk from current position to `target + 20%`, then search backward for best boundary
  in that window (prefer section > paragraph > sentence)
- If chunk would exceed `target + 20%` with no boundary found, force-split on last
  sentence break before the hard cap

**Overlap**:

- Last `overlap_chars` of chunk N become the prefix of chunk N+1
- Overlap starts from the nearest sentence boundary ≥ `overlap_chars` back, so the
  overlap itself is clean
- Prevents fragments sitting on a chunk boundary from being missed by both scouts

**Typical outcome** for a 300K-char paper with target 200K, overlap 4K:
- 2 chunks (first ~200K, second ~104K including 4K overlap)
- For most papers (<200K), 1 chunk → chunking is a no-op

**Deduplication** (post-scout):

- Scouts return extracts as a list of `{quote: str, location: str}` items (JSON)
- Dedupe by normalized quote text (whitespace-collapsed, lowercased prefix match on
  first 80 chars) — overlap zone will produce identical quotes from both chunks
- Merge `location` hints when duplicates found

**Section-hint passthrough**:

- The chunker tags each chunk with the section header it starts in (if detected)
- Passed to the scout prompt as `[CHUNK FROM SECTION: <name>]` — gives the scout a
  cheap anchor without needing to re-derive location

### Parallelism

- Scout × chunk is a flat fan-out. For a paper with 2 chunks and 6 scouts = 12 tasks
  submitted to the existing `ThreadPoolExecutor`. No nested pools.
- `max_workers` in `config.yaml` should be bumped if it's currently sized for 6
  (6 main agents) — consider `min(20, scout_count × chunk_count)` during scout phase.

### Cost note

N chunks × 6 scouts × per-call overhead. Gemini Flash is cheap enough that even for
a 10-chunk paper this stays well below main-agent cost. Still — if a scout returns
empty extracts for a chunk (nothing relevant found), that's fine and expected.

---

## Failure Mode That Triggered This Design

Run: `Emotion-Concepts-and-their-Function-in-a-Large_22042026_Gemini`
- PDF: 50MB
- Model: `google/gemini-3.1-pro-preview` via OpenRouter
- Agents 2 and 3 returned `content: null` (context overflow or filtering)
- Error: `TypeError: expected string or bytes-like object, got 'NoneType'` in
  `extract_json_from_output()` — fixed in same session by adding null guard
- Agents 1, 4, 5, 6 completed (parallel execution); synthesis never ran
- Root fix applied: `call_openrouter` now raises `ValueError` on null content

---

## Follow-up: Agent 7 Split (7a Technical + 7b Digest)

Agent 7 currently does two incompatible jobs in one call: rigorous technical synthesis
and narrative public digest (EN + PL). Both suffer from the mix, and Agent 7 also
still receives the full paper — a residual overflow risk.

### Step 1 (minimal, ship first): drop paper from Agent 7 input

In `orchestrator.py` around line 1020, stop passing `paper_content` to Agent 7. All
metrics are already in the six agent JSONs; the paper text is redundant. This
single change removes the last full-paper-overflow vector from the pipeline.

### Step 2 (quality improvement): split into 7a + 7b

- **Agent 7a — Technical Synthesis**
  - Input: Agent 0 summary + six agent JSONs (no paper)
  - Output: PART 1–9 technical report
  - Low temperature, rigor-focused prompt
  - `max_tokens: 12288`

- **Agent 7b — Public Digest**
  - Input: Agent 7a output + paper summary
  - Output: EN + PL digest (200–300 words each)
  - Higher temperature, storytelling prompt
  - `max_tokens: 4096`
  - Can use a different model later if desired (e.g., a model that writes
    better Polish)

New files: `agents/agent_7a_technical.md`, `agents/agent_7b_digest.md`.
Orchestrator gains Phase 4 after the existing Phase 3.

Benefits:
- Digest PL stops sounding like a translation (separate prompt, separate temperature)
- Technical synthesis stops competing with digest for tokens
- Digest can be re-run alone without repeating the expensive synthesis call
- Failure isolation: if digest fails, synthesis is still saved

---

## Open Questions

- Should scouts use a cheaper/faster model (e.g., Gemini Flash) to reduce cost?
- Should scout output be saved to `results/` for inspection and debugging?
- Should Agent 0 be modified to produce section extracts inline (eliminating the
  fictional `paper_abstract.txt` references), or should section extraction move to
  a pre-processing step before any LLM call?
- For the primary section passed to main agents: extract from Agent 0's response,
  or use heuristic header detection on the raw text?
