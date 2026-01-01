# Paper Analysis System

**Multi-model AI paper analysis with 8-agent architecture**

A systematic framework for critically analyzing scientific papers using 8 specialized AI agents. Works with Claude, OpenAI, Gemini, and 200+ models via OpenRouter. Generates both **technical analysis** and **public-facing digests** in English and Polish.

---

## Quick Start

```bash
cd paper-analysis-system

# First time setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env  # Add your API key

# Run
python cli.py
```

**Daily use:**
```bash
source venv/bin/activate
python cli.py
```

---

## Features

| Feature | Description |
|---------|-------------|
| **8-Agent Pipeline** | Orchestrator + 7 specialized analysis agents |
| **Smart Routing** | Agent 0 detects paper type, skips irrelevant agents |
| **Multi-Model** | Claude, GPT, Gemini, 200+ via OpenRouter |
| **Parallel Execution** | Run agents 1-6 simultaneously (3-5x faster) |
| **Batch Mode** | Analyze multiple papers in one session |
| **Resume Capability** | Continue interrupted analyses |
| **Multi-Format** | PDF, EPUB, XPS, MOBI, TXT, MD, and more |
| **Retry Logic** | Automatic retry with exponential backoff |
| **Configurable** | Customize via `config.yaml` |

---

## 8-Agent Analysis Pipeline

```
Paper Input
    │
    ▼
┌─────────────────────────────────────┐
│  Agent 0: Orchestrator              │  ← Detects paper type
│  - Paper type detection             │  ← Routes to appropriate agents
│  - Creates shared summary           │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│  Agents 1-6: Analysis               │  ← Can run in parallel
│  1. Methodology & Representation    │
│  2. Prompts & Instructions *        │  ← *Only for LLM papers
│  3. Benchmarks & Task-Ecology       │
│  4. Safety, Bias & Threats          │
│  5. Reproducibility & Evidence      │
│  6. Conclusions & Claims            │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│  Agent 7: Synthesis                 │  ← Integrates all outputs
│  - Technical synthesis              │
│  - Public digest (English)          │
│  - Public digest (Polish)           │
└─────────────────────────────────────┘
    │
    ▼
Results saved to: results/{Paper}{Date}{Model}/
```

### Paper Type Detection

Agent 0 automatically detects paper type and routes accordingly:

| Paper Type | Agent 2 (Prompts) | Notes |
|------------|-------------------|-------|
| `LLM_EVAL` | Runs | Prompts are central |
| `COMPUTER_VISION` | Skipped | No prompts typically |
| `TRADITIONAL_ML` | Conditional | If prompts mentioned |
| `SYSTEMS` | Skipped | Infrastructure focus |
| `THEORY` | Skipped | Mathematical focus |
| `OTHER` | Runs | Better safe than sorry |

---

## Usage

### Interactive CLI

```bash
python cli.py
```

Options:
1. Choose connection (OpenRouter / Direct API)
2. Select model from menu
3. Choose mode (Single / Batch)
4. Select paper(s)
5. Enable parallel execution (optional)

### Command Line

```bash
# Basic usage
python orchestrator.py papers/your_paper.pdf

# With parallel execution (3-5x faster)
python orchestrator.py papers/your_paper.pdf --parallel

# Resume interrupted analysis
python orchestrator.py papers/your_paper.pdf --resume

# Custom config file
python orchestrator.py papers/your_paper.pdf --config my_config.yaml

# Verbose logging
python orchestrator.py papers/your_paper.pdf --verbose
```

### Batch Mode

Analyze multiple papers:
```bash
python cli.py
# Select "Batch mode (multiple papers)"
# Enter: 1,3,5 or "all"
```

---

## Supported File Formats

### Document Formats (via PyMuPDF)
- `.pdf` - PDF documents
- `.epub` - E-books
- `.xps` - Microsoft XPS
- `.mobi` - Kindle format
- `.fb2` - FictionBook
- `.cbz` - Comic book archives
- `.svg` - Vector graphics

### Text Formats
- `.txt` - Plain text
- `.md` - Markdown
- `.rst` - reStructuredText
- `.tex` - LaTeX

---

## Configuration

### Environment Variables (`.env`)

```bash
# OpenRouter (recommended - 200+ models)
OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# Or use direct APIs:
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-sonnet-4-20250514

OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo

GOOGLE_API_KEY=...
GEMINI_MODEL=gemini-2.0-flash-exp
```

### Configuration File (`config.yaml`)

```yaml
# API settings
temperature: 0.7
max_tokens:
  default: 8192
  anthropic: 8192
  openai: 8192

# Request timeout (seconds)
timeout: 300

# Retry settings
retry:
  max_retries: 3
  base_delay: 2.0

# Agent execution
agents:
  run_parallel: false      # Set true for parallel execution
  parallel_workers: 3      # Number of concurrent agents
  conditional_agent_2: true  # Skip Agent 2 for non-LLM papers

# Paper validation
validation:
  min_paper_length: 1000
  min_paper_words: 200
```

---

## Output Structure

```
results/{PaperName}{DDMMYYYY}{Model}/
├── final_synthesis.md       ← START HERE
├── agent_00_orchestrator.md ← Paper type detection
├── agent_1_output.md        ← Methodology
├── agent_2_output.md        ← Prompts (if applicable)
├── agent_3_output.md        ← Benchmarks
├── agent_4_output.md        ← Safety
├── agent_5_output.md        ← Reproducibility
└── agent_6_output.md        ← Conclusions
```

### final_synthesis.md Contains:

1. **Technical Synthesis**
   - Core findings with metrics
   - Mechanism explanation
   - Prompt-dependent effects
   - Visual evidence integration
   - Interpretive scope boundaries

2. **Public Digest (English)** - 200-300 words, ready to publish

3. **Public Digest (Polish)** - 200-300 words, ready to publish

---

## Performance

| Paper Size | Sequential | Parallel |
|------------|------------|----------|
| 8 pages | ~3 min | ~1.5 min |
| 20 pages | ~8 min | ~3 min |
| 45 pages | ~15 min | ~6 min |

*Times vary by model and API latency*

---

## Directory Structure

```
paper-analysis-system/
├── cli.py                  # Interactive CLI
├── orchestrator.py         # Main orchestration engine
├── workflow_manager.py     # File/workflow management
├── utils.py                # Shared utilities
├── config.yaml             # Configuration file
├── .env                    # API keys (create from .env.example)
│
├── agents/                 # Agent system prompts
│   ├── agent_00_orchestrator.md
│   ├── agent_1_methodology.md
│   ├── agent_2_prompts.md
│   ├── agent_3_benchmarks.md
│   ├── agent_4_safety.md
│   ├── agent_5_reproducibility.md
│   ├── agent_6_conclusions.md
│   └── agent_7_synthesis.md
│
├── papers/                 # Input papers
├── results/                # Analysis outputs
└── tests/                  # Test suite
```

---

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test
python -m pytest tests/test_core.py::TestWorkflowManager -v
```

---

## Available Models (OpenRouter)

| # | Model | Best For |
|---|-------|----------|
| 1 | Claude 3.5 Sonnet | Best overall quality |
| 2 | GPT-4o | Multimodal analysis |
| 3 | GPT-5.1 | Latest capabilities |
| 4 | Gemini 3 Pro | Google's latest |
| 5 | Grok Code Fast | Code-heavy papers |
| 6 | Kimi K2 Thinking | Extended reasoning |
| 7 | Qwen 3 VL | Multimodal |
| 8 | MiniMax M2 | Cost-effective |
| 9 | GPT OSS 120B | Open source |

**200+ more available via OpenRouter**

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| API key not found | Check `.env` exists with correct format |
| Analysis interrupted | Use `--resume` flag to continue |
| Rate limit errors | Retry logic handles automatically |
| Long paper timeout | Increase `timeout` in config.yaml |
| PDF extraction fails | Check PyMuPDF: `pip install pymupdf` |

### Resume Interrupted Analysis

```bash
python orchestrator.py papers/paper.pdf --resume
```

The system saves state after each agent completes.

---

## Requirements

- Python 3.8+
- PyMuPDF (`pip install pymupdf`)
- API key from any supported provider
- Internet connection

---

## API Documentation

- **OpenRouter:** https://openrouter.ai/docs
- **Claude:** https://docs.anthropic.com
- **OpenAI:** https://platform.openai.com/docs
- **Gemini:** https://ai.google.dev/docs

---

## License

MIT License - See LICENSE file for details.

---

**Start analyzing:**
```bash
python cli.py
```
