# AI Paper Critic

**Multi-agent system for critical analysis of scientific papers**

8 specialized AI agents examine a research paper from 7 independent perspectives — methodology, prompts, benchmarks, safety, reproducibility, claims, and synthesis — producing a technical report and public digests in English and Polish.

Every finding an agent reports must be backed by a verbatim quote from the paper. No quote, no finding. This is the single rule that keeps the pipeline honest (see "How the prompts evolved" below for why it became necessary).

## Why this exists

LLMs are sycophantic by default. Ask any model to summarize a paper and you'll get: *"This groundbreaking study presents a novel framework..."* — polite, enthusiastic, and useless for actual critical reading.

I built this system to break that pattern. Instead of one model producing one agreeable summary, 8 agents with enforced critical perspectives analyze the same paper. Each agent has a narrow focus and explicit instructions to find what's **missing**, not just describe what's there.

The result: an honest, multi-lens assessment that catches overclaims, hidden biases, reproducibility gaps, and prompt sensitivity — things a single polite summary would never surface.

## How it works

```
Paper → Agent 0 (Router) → Agents 1-6 (parallel) → Agent 7 (Synthesis) → Output
```

| Agent | Perspective | Key question |
|-------|------------|--------------|
| 0 — Orchestrator | Paper type detection, shared context; tags every summary sentence as `[CLAIM]` (authors say) or `[FINDING]` (observed result) so downstream agents are not primed | What kind of paper is this? What should we skip? |
| 1 — Methodology | Experimental design vs. reality | Does the experiment actually model what it claims to? |
| 2 — Prompts | Instruction sensitivity (LLM papers only) | Do results change if you rephrase the prompt? |
| 3 — Benchmarks | Test validity and ecological realism | Do these benchmarks prove what authors say they prove? |
| 4 — Safety & Bias | Threat model, fairness, misuse potential, conflicts of interest | Who could misuse this? Who funded it and who benefits? |
| 5 — Reproducibility | Evidence quality, statistical rigor | Can anyone actually replicate this? |
| 6 — Claims | Evidence-to-claim mapping, overclaims, limitations acknowledged vs. not acknowledged | Do the numbers support the conclusions? What did the authors not admit? |
| 7 — Synthesis | Cross-checks agents 1–6 for hallucinations, ranks findings, separates echo chamber from genuine consensus, surfaces tensions; then writes the technical synthesis and the public digests (EN/PL) | What's the honest verdict across all lenses — and where do the lenses disagree? |

Agent 0 detects the paper type (LLM, CV, ML, Systems, Theory) and routes intelligently — e.g., skipping prompt analysis for computer vision papers where prompts don't exist.

## Prompt engineering techniques

The agents' prompts are designed around one observation: **LLMs default to being polite, general, and confirmatory.** Every technique below is a countermeasure:

- **GOOD/BAD output examples** — forces concrete metrics instead of vague statements
- **"Do not summarize the entire paper"** — prevents agents from re-summarizing instead of analyzing their lens
- **"Identify what is MISSING"** — counteracts confirmation bias; LLMs describe what exists, not what's absent
- **Binary verdicts** (`deployment_ready: true/false`, `overclaims_detected: true/false`) — prevents hedging
- **ID labeling (P1, P2, V1, E1...)** — preserves traceability across multi-agent pipeline
- **Routing / conditional execution** — prevents hallucination when analysis is irrelevant
- **"Not a translation"** — Polish digest must sound native, not like translated English
- **Blocking citation requirement** — each finding carries a verbatim quote; an output without quotes is treated as a hallucination and retried
- **`primary_concern` instead of `summary`** in the output schema — the word "summary" nudges the model into paraphrase; "concern" forces critique
- **`no_critical_issues_found: true` escape hatch** — an agent that finds nothing strong in its lens says so with a reason, instead of inventing generic concerns
- **Flexible `top_findings` (1–5)** instead of a fixed top-3 — one strong finding beats three padded ones
- **Concrete JSON examples in every schema** — without them a model once returned the string `"1-5 (1=impossible, 5=fully reproducible)"` as a reproducibility score

Full analysis of all prompt techniques: see [PUBLIC_DIGEST_GUIDE.md](PUBLIC_DIGEST_GUIDE.md) → "Agent Architecture & Prompt Design" section.

## How the prompts evolved (and why they are long)

The current prompts (May 2026) are deliberately longer than the March 2026 versions that shipped in the first public release. Short version of the story, documented in full in [PROMPTS_HISTORY.md](PROMPTS_HISTORY.md) and [CASE_STUDY_BRODEUR_2026_05_09.md](CASE_STUDY_BRODEUR_2026_05_09.md) (both in Polish):

- **November 2025:** prompts with 4–6 explicit sub-sections per agent ("identify all entities", "quote verbatim all prompts") produced deep, specific critique.
- **March 2026:** a refactor shortened the prompts to optimize token cost, missing fields and parse failures — metrics that are easy to measure. Critique quality is not, so it silently degraded. A textbook case of optimizing the proxy.
- **May 2026:** a run on Brodeur et al. (*Performance of a large language model on the reasoning tasks of a physician*, Science 2026) exposed the damage: generic content, two agents hallucinating "physician-curated EHR data" where the paper explicitly says "raw, unprocessed EHR", an echo chamber across lenses, and the paper's strongest weaknesses (n=2 physicians in the flagship experiment, non-significant landmark cases, a Microsoft co-author evaluating an OpenAI model on Azure) missed entirely.
- **Fix (phase 1, shipped):** November prompt structure restored plus five system-level fixes (the citation requirement, `primary_concern`, the escape hatch, flexible findings, JSON examples), a conflict-of-interest section in the safety agent, and an "acknowledged vs. not acknowledged limitations" section in the claims agent.
- **Phase 2 (planned, not implemented):** section-aware loading and two-pass agents for long papers — see [PHASE_2_REFACTOR_PLAN.md](PHASE_2_REFACTOR_PLAN.md). Smaller plans live in [plans/](plans/).

**Acceptance test before any prompt change:** run the pipeline on the Brodeur preprint (arXiv 2412.10849) and check that it finds at least 5 of the 9 known issues listed in PROMPTS_HISTORY.md. Fewer than 5 means the change hurt quality — revert it.

**The schema contract is two-sided:** the JSON output format in each `agents/agent_X_*.md` and the `REQUIRED_FIELDS` validator in `orchestrator.py` must match. Edit one, update the other.

## Quick start

```bash
git clone https://github.com/martinmajsawicki/ai-paper-critic.git
cd ai-paper-critic

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — add your API key (OpenRouter recommended)

python cli.py
```

## Usage

### Interactive CLI

```bash
python cli.py
```

Guides you through: connection method → model selection → paper selection → execution mode (sequential/parallel/batch).

### Command line

```bash
# Basic
python orchestrator.py papers/paper.pdf

# Parallel execution (3-5x faster)
python orchestrator.py papers/paper.pdf --parallel

# Resume interrupted analysis
python orchestrator.py papers/paper.pdf --resume
```

### Batch mode

Analyze multiple papers in one session — select "Batch mode" in CLI or pass multiple files.

## Supported models

Via [OpenRouter](https://openrouter.ai) (recommended) or direct API:

| Tier | Model | Context | Notes |
|------|-------|---------|-------|
| SOTA | Claude Opus 4.6 | 1M | Best critical analysis quality |
| SOTA | GPT-5.4 | 1M | Strong alternative, cheaper |
| Mid | Gemini 3.1 Pro | 1M | Good balance of quality and cost |
| Mid | Kimi K2.5 | 262K | MoE 1T params, strong reasoning |
| Budget | DeepSeek V3.2 | 128K | 90% quality for 1/50th the price |
| Budget | Gemini 3.1 Flash Lite | 1M | Ultra-cheap, good for batch |

Direct API support: Anthropic Claude, OpenAI GPT, Google Gemini.

## Supported file formats

**Documents** (via PyMuPDF): PDF, EPUB, XPS, MOBI, FB2, CBZ, SVG

**Text**: TXT, MD, RST, TEX

## Output

```
results/{SanitizedName}_{DDMMYYYY}_{Model}/
├── final_synthesis.md       ← start here
├── agent_00_orchestrator.md
├── agent_1_output.md
├── agent_2_output.md        ← only for LLM papers
├── agent_3_output.md
├── agent_4_output.md
├── agent_5_output.md
└── agent_6_output.md
```

`final_synthesis.md` contains:
1. **Technical synthesis** — cross-agent critical analysis with preserved metrics
2. **Public digest (English)** — 200-300 words, narrative, skeptical
3. **Public digest (Polish)** — native Polish, not translated

## Configuration

### API keys (`.env`)

```bash
# OpenRouter (recommended — 200+ models)
OPENROUTER_API_KEY=sk-or-v1-your-key

# Or direct APIs:
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
```

### Analysis settings (`config.yaml`)

```yaml
temperature: 0.7
max_tokens:
  default: 8192
timeout: 300
retry:
  max_retries: 3
  base_delay: 2.0
agents:
  run_parallel: false
  parallel_workers: 3
  conditional_agent_2: true
```

## Project structure

```
ai-paper-critic/
├── cli.py                     # Interactive CLI
├── orchestrator.py            # Agent orchestration engine
├── workflow_manager.py        # File and workflow management
├── utils.py                   # Shared utilities
├── detect_model.py            # Model detection helper
├── config.yaml                # Configuration
├── .env.example               # API key template
├── agents/                    # Agent system prompts (the core)
│   ├── agent_00_orchestrator.md
│   ├── agent_0_preprocessing.md
│   ├── agent_1_methodology.md
│   ├── agent_2_prompts.md
│   ├── agent_3_benchmarks.md
│   ├── agent_4_safety.md
│   ├── agent_5_reproducibility.md
│   ├── agent_6_conclusions.md
│   └── agent_7_synthesis.md
├── PUBLIC_DIGEST_GUIDE.md     # Digest guidelines + agent architecture docs
├── PROMPTS_HISTORY.md         # Why the prompts look the way they do (PL) — read before editing agents/
├── CASE_STUDY_BRODEUR_2026_05_09.md  # Full diagnosis of the May 2026 failure run (PL)
├── PHASE_2_REFACTOR_PLAN.md   # Planned refactor for long papers (PL)
├── plans/                     # Smaller design notes (error handling, scout agent)
├── papers/                    # Your papers (not tracked)
├── results/                   # Analysis outputs (not tracked)
└── tests/                     # Test suite
```

## Failure handling

An agent that fails (API error, timeout, malformed JSON) no longer kills the run. The orchestrator dumps the raw API failure to the results folder, marks the agent as failed with an explicit marker, repairs common JSON defects (trailing commas) before parsing, validates every output against `REQUIRED_FIELDS`, and lets the synthesis agent proceed on the outputs that did succeed — with the failure visible in the final report rather than silently missing.

## Requirements

- Python 3.8+
- PyMuPDF (`pip install pymupdf`)
- API key from any supported provider
- Internet connection

## Inspiration and credit

The agent prompts and analysis perspectives were developed through iterative experimentation (November 2025 – May 2026) with scientific papers from AI/ML, medicine, social science, and media studies. The system was built with assistance from Claude (Anthropic) — including the March 2026 refactor that degraded prompt quality, which is documented here as a lesson rather than hidden.

## License

MIT — do whatever you want with it. Attribution appreciated.
