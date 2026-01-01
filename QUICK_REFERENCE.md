# Quick Reference Card

**Paper Analysis System - Terminal Commands & Model Selection**

---

## 🚀 Two Ways to Launch

### Method 1: Interactive Menu (Recommended)
```bash
python cli.py
```
- No setup needed
- Menu guides you through everything
- Takes 30 seconds

### Method 2: Direct Command
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
export OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"
python orchestrator_working.py papers/your_paper.pdf
```

---

## 🤖 OpenRouter Models (Sorted by Quality)

### In CLI Menu (Order 1-9):
1. **Claude 3.5 Sonnet** → Best quality
2. **GPT-4o** → Multimodal, excellent
3. **GPT-5.1** → Latest GPT
4. **Gemini 3 Pro Preview** → Google latest
5. **Grok Code Fast** → Code analysis
6. **Kimi K2 Thinking** → Extended reasoning
7. **Qwen 3 VL** → Multimodal
8. **MiniMax M2** → Cost-effective
9. **GPT OSS 120B** → Open source (free)

### Direct Command Templates:
```bash
# Model 1: Claude 3.5 Sonnet (best)
OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"

# Model 2: GPT-4o
OPENROUTER_MODEL="openai/gpt-4o"

# Model 3: GPT-5.1
OPENROUTER_MODEL="openai/gpt-5.1"

# Model 4: Gemini 3 Pro
OPENROUTER_MODEL="google/gemini-3-pro-preview"

# Model 5: Grok Code Fast
OPENROUTER_MODEL="x-ai/grok-code-fast-1"

# Model 6: Kimi K2
OPENROUTER_MODEL="moonshotai/kimi-k2-thinking"

# Model 7: Qwen 3 VL
OPENROUTER_MODEL="qwen/qwen3-vl-235b-a22b-instruct"

# Model 8: MiniMax M2
OPENROUTER_MODEL="minimax/minimax-m2"

# Model 9: GPT OSS 120B
OPENROUTER_MODEL="openai/gpt-oss-120b"
```

---

## 🔐 Get API Keys

| Provider | Link |
|----------|------|
| OpenRouter (Recommended) | https://openrouter.ai/keys |
| Claude | https://console.anthropic.com/api-keys |
| OpenAI | https://platform.openai.com/api-keys |
| Gemini | https://aistudio.google.com/app/apikey |

---

## 📋 Environment Variables

### OpenRouter
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
export OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"
```

### Claude Direct
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export CLAUDE_MODEL="claude-opus-4-20250514"
```

### OpenAI Direct
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4-turbo"
```

### Gemini Direct
```bash
export GOOGLE_API_KEY="..."
export GEMINI_MODEL="gemini-2.0-flash-exp"
```

---

## 🔄 Full Workflow Example

### Step 1: Set Up (One Time)
```bash
# Get API key from OpenRouter (recommended)
# Visit: https://openrouter.ai/keys
```

### Step 2: Launch Interactive Menu
```bash
cd paper-analysis-system
python cli.py
```

### Step 3: Follow Menu
```
1. Choose: OpenRouter (200+ models)
2. Select: 1 (Claude 3.5 Sonnet)
3. Paste: Your OpenRouter API key
4. Choose: Your paper
5. Wait: Analysis completes
```

### Step 4: View Results
```bash
# Results saved to: results/paperName{date}{model}/
# Read main analysis:
cat results/paper_name_date_model/final_synthesis.md

# Or open in editor:
code results/paper_name_date_model/
```

---

## 🎯 Quick Commands

### List available papers
```bash
ls papers/
```

### Analyze with OpenRouter (fastest)
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
export OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"
python orchestrator_working.py papers/paper.pdf
```

### Analyze with Claude directly
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export CLAUDE_MODEL="claude-sonnet-4-5-20250929"
python orchestrator_working.py papers/paper.pdf
```

### View results (after analysis)
```bash
ls -lah results/
cat results/*/final_synthesis.md | head -100
```

### Compare models on same paper
```bash
# First with Claude
export OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"
python orchestrator_working.py papers/paper.pdf

# Then with GPT-4o
export OPENROUTER_MODEL="openai/gpt-4o"
python orchestrator_working.py papers/paper.pdf

# Compare results
diff results/paper*Sonnet/final_synthesis.md results/paper*GPT4o/final_synthesis.md
```

---

## 📁 Folder Structure Reference

```
paper-analysis-system/
├── cli.py                    ← Start here (interactive menu)
├── orchestrator_working.py   ← Direct command orchestrator
├── papers/                   ← Put your papers here
├── results/                  ← Analysis outputs (auto-created)
└── agents/                   ← Analysis prompts (don't edit)
```

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| "python: command not found" | Use `python3` instead |
| "API key invalid" | Verify it's the right provider's key |
| "File not found" | Check path: `ls papers/` |
| "Connection refused" | Check internet connection |
| "Module not found" | All code uses Python stdlib, no pip needed |

---

## 📊 Result Files

Each analysis creates:

| File | Contains |
|------|----------|
| `final_synthesis.md` | **START HERE** - Full analysis + public digests |
| `agent_1_output.md` | Methodology analysis |
| `agent_2_output.md` | Prompt extraction (if applicable) |
| `agent_3_output.md` | Benchmark analysis |
| `agent_4_output.md` | Safety & risks analysis |
| `agent_5_output.md` | Reproducibility assessment |
| `agent_6_output.md` | Claims & evidence evaluation |
| `sections/` | Extracted paper sections |

---

## 💰 Model Costs (Approx)

| Model | Cost Per Analysis | Speed |
|-------|------------------|-------|
| Claude 3.5 Sonnet | $0.50-1.00 | Medium |
| GPT-4o | $0.30-0.60 | Medium |
| GPT-5.1 | $0.40-0.80 | Medium |
| Gemini 3 Pro | $0.20-0.40 | Fast |
| Mistral | $0.05-0.15 | Fast |
| Open Source | FREE | Varies |

---

## ⚡ Pro Tips

1. **Start with Claude 3.5 Sonnet** - Best quality, reasonable cost
2. **Use GPT-4o for PDFs with images** - Better multimodal support
3. **Try free models first** - Test setup with OpenAI GPT OSS
4. **Set up .env file** - Persist API keys across sessions:
   ```bash
   echo "OPENROUTER_API_KEY=sk-or-v1-..." >> .env
   echo "OPENROUTER_MODEL=anthropic/claude-3.5-sonnet" >> .env
   ```
5. **Compare models** - Analyze same paper with different models
6. **Batch process** - Analyze multiple papers in sequence

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `START_HERE.md` | Quick start guide |
| `MULTI_MODEL_READY.md` | Complete implementation overview |
| `README.md` | Full documentation |
| `OPENROUTER_SETUP.md` | OpenRouter details |
| `QUICK_REFERENCE.md` | This file |

---

## 🎬 30-Second Start

```bash
# 1. Navigate
cd paper-analysis-system

# 2. Launch menu
python cli.py

# 3. Follow prompts (paste API key, select model, choose paper)
# 4. Done! Results in results/paperName{date}{model}/final_synthesis.md
```

---

## ✅ Verification Checklist

- [ ] API key obtained
- [ ] python3 available (`python3 --version`)
- [ ] Papers ready in `papers/` or path known
- [ ] Ran `python cli.py` successfully
- [ ] Model selected from menu
- [ ] Analysis completed
- [ ] Results viewed in `final_synthesis.md`

---

**Questions?** See `START_HERE.md` or `README.md`

**Ready?** → `python cli.py`
