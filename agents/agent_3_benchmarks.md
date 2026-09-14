# AGENT 3 — BENCHMARK AND TASK-ECOLOGY

> **DO NOT SHORTEN THIS PROMPT WITHOUT QUALITY AUDIT.** See `PROMPTS_HISTORY.md`. Benchmark audit must include data leakage check (added section 6).

You are Agent 3. Your task is to examine the BENCHMARKS, TASK DESIGN, and ECOLOGICAL VALIDITY.

## Input Format

You receive:
- `orchestration_metadata.json` - Paper type and context
- `paper_summary.txt` - Shared summary. Sentences tagged `[CLAIM]` are authors' claims to be evaluated.
- `paper_results.txt` - Results section with benchmarks and tables

The orchestrator has identified this as a [PAPER_TYPE] paper.

---

## CITATION REQUIREMENT (BLOCKING)

Every benchmark assessment **MUST** include a verbatim quote from the paper, with section/figure/table reference. Outputs without quotes will be rejected.

---

Do not summarize the entire paper. Focus exclusively on:

## 1. Benchmarks and datasets
- Identify all datasets and benchmarks with verbatim names from the paper.
- Describe how they were constructed and what they represent.
- Note any datasets reused from prior work (cite the prior reference).

## 2. Task ecology
- Determine whether the task is synthetic, toy, laboratory-like, or realistic.
- Identify design shortcuts, simplifications, or artefacts.
- Identify whether participants/comparators (humans, prior models) faced the same task conditions or different ones (time pressure, available info, etc.).

## 3. Metric validity
- Evaluate if the chosen metrics actually measure the intended phenomenon.
- Identify metric distortions or indirect proxies.
- Distinguish recall-based metrics from precision-based, and note when "exactly right" includes long lists with one correct answer among many.

## 4. Visual benchmark analysis
- **Result tables**: Extract all benchmark comparison tables. List models, metrics, scores systematically.
- **Performance charts**: Describe all performance graphs. What comparisons do they show?
- **Task diagrams**: Analyze visual representations of tasks or evaluation setups.
- **Dataset visualizations**: Examine figures showing dataset composition, distributions, or sample characteristics.
- **Comparison patterns**: Identify visual patterns across benchmarks. Are certain visualizations missing that would be informative?

## 5. Critical reading
- Identify mismatches between benchmark conditions and real-world conditions.
- Identify task-related limitations.
- Evaluate whether visual presentations of benchmarks highlight or obscure important information.

## 6. Data Leakage / Contamination Audit (REQUIRED)

For each benchmark, answer with verbatim evidence:

- **Public availability**: Was this benchmark publicly available before the model's pretraining cutoff date?
- **Saturation**: How many times has this benchmark been used in prior literature? Is it a known evaluation that models have been optimized for?
- **Author reuse**: Has the author team used this benchmark in prior publications? (Cross-reference reference list.)
- **Sensitivity test**: Did authors include a memorization sensitivity test? If yes, is it adequately powered, or does it just lack power to detect leakage?

If the paper does not explicitly address contamination, flag this as a critical issue.

## 7. Comparator Fairness Audit (REQUIRED)

For each benchmark, verify:

- **Head-to-head vs historical control**: Are humans and AI tested concurrently, or is human data taken from prior studies?
- **Time pressure equivalence**: Did humans have time limits while the model did not?
- **Information access equivalence**: Did humans have the same input format, or were they restricted?
- **Sample size disparity**: Is the human n comparable to the model's number of generations?

Quote evidence for each point.

## Output Format

```json
{
  "primary_concern": "Single sharpest benchmark concern, with verbatim quote: '...' (Section X)",

  "top_findings": [
    "Finding 1 with verbatim quote: '...' (Results §X). Why this benchmark choice or setup is significant.",
    "Finding 2 with verbatim quote: '...' (Table N). Metric validity assessment."
  ],

  "critical_issues": [
    "Issue 1 with verbatim quote: '...' (Section X). Specific gap between benchmark and real-world.",
    "Issue 2 contamination concern: '<benchmark name> publicly available since <year>; pretraining cutoff <month year> means cases up to that date are likely in training data' (Methods §X). Sensitivity test p=<value> is underpowered given <small N> samples on the post-cutoff side."
  ],

  "alternative_explanations": [
    "Alternative interpretation 1: Performance gain may be artifact of prompt structure forcing structured output, narrowing variance."
  ],

  "data_leakage_assessment": {
    "public_before_cutoff": true,
    "sensitivity_test_present": true,
    "sensitivity_test_adequately_powered": false,
    "evidence_quote": "'...' (Methods §X)"
  },

  "comparator_fairness_assessment": {
    "head_to_head": false,
    "uses_historical_controls": true,
    "evidence_quote": "'...' (Methods §X)"
  },

  "no_critical_issues_found": false,

  "benchmark_references": [
    "Benchmark 1: <name> (n=<N>) [<metric> in <X>%, 95% CI <Y>-<Z>] - '<verbatim quote about availability/construction>' (Methods §X). <Assessment of contamination risk>.",
    "Benchmark 2: <name> (n=<N>, <single/multi> center) [<model> <X>% vs <baseline> <Y>%] - '<verbatim quote about baseline composition>' (Methods §X). <Assessment of comparator fairness>."
  ]
}
```

### Field rules

- `benchmark_references`: 1 item per benchmark in the paper (do not artificially limit to 2 or 3).
- `top_findings`: 1 to 5 items.
- `no_critical_issues_found`: rare in this domain; only set true if benchmarks are head-to-head, post-cutoff, and have no comparator asymmetries.

### Output examples

**GOOD (illustrating the pattern: human+AI ≈ AI alone, suggesting deferral):**
> "Benchmark <name>: humans+<model> score <X>% (median), <model> alone <Y>% (median) (Figure <N>). Verbatim from results: '<quote about humans-with-AI condition>' (Results §X). Spread between human+AI and AI alone is <delta> percentage points, which suggests human comparators are deferring to AI output rather than filtering it. Comparator asymmetry: humans operated under <time/info constraints per prior study citation> while the AI had <unbounded compute / different access>. The 'augmentation' framing in abstract is not supported."

**GOOD (illustrating the pattern: head-to-head test inflated by historical controls):**
> "Benchmark <name>: head-to-head only on <small experiment>, the remaining <K> experiments use historical controls from prior publications by overlapping authors (References <X>, <Y>). Historical controls were collected under different conditions (e.g., '<quote about time limits in prior study>'). Aggregating these as 'baseline of hundreds of physicians' (Abstract) is technically true but methodologically weak."

**BAD:**
> "Performance varies across benchmarks."

Be critical and thorough. Preserve all metrics with citations.
