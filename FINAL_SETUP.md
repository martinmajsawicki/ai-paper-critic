# Final Setup - Complete Instructions

**Get your paper-analysis-system running in 5 minutes**

---

## What You Have Now

✅ **Interactive CLI menu** - Choose models with numbers (1-9)
✅ **Multi-model support** - Claude, OpenAI, Gemini, OpenRouter (200+ models)
✅ **`.env` file support** - Set keys once, use forever
✅ **Terminal/IDE ready** - Works on any terminal, no Claude Code needed
✅ **Professional setup** - Industry-standard approach with `.env`

---

## 5-Minute Setup

### Step 1: Get API Key (2 minutes)

**OpenRouter (Recommended - 200+ models):**
- Visit: https://openrouter.ai/keys
- Sign in with Google
- Copy API key (starts with `sk-or-v1-`)

Or choose another provider:
- **Claude:** https://console.anthropic.com/api-keys
- **OpenAI:** https://platform.openai.com/api-keys
- **Gemini:** https://aistudio.google.com/app/apikey

### Step 2: Create `.env` File (1 minute)

```bash
# Navigate to system
cd paper-analysis-system

# Copy template
cp .env.example .env

# Edit and paste your API key
nano .env
```

In the editor:
```bash
# Find this line:
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# Replace with your actual key:
OPENROUTER_API_KEY=sk-or-v1-abc123xyz789...

# Save and exit (Ctrl+X, Y, Enter for nano)
```

### Step 3: Test It Works (1 minute)

```bash
# Run the CLI
python cli.py

# If you see the menu, it's working!
# The API key should be loaded automatically from .env
```

### Step 4: Add Your Paper (1 minute)

```bash
# Copy your paper to papers/ directory
cp /path/to/your/paper.pdf papers/

# Or just use an existing paper for testing
```

### Done! 🎉

You're ready to analyze papers!

---

## How to Use (After Setup)

### Every Time You Want to Analyze a Paper:

```bash
cd paper-analysis-system
python cli.py
```

Then:
1. Choose connection method (usually OpenRouter)
2. Select model from menu (1-9)
3. Choose your paper
4. Analysis starts automatically

**No more API key entry needed!**

---

## What `.env` File Does

```
.env file in paper-analysis-system/:
├─ OPENROUTER_API_KEY=sk-or-v1-...   ← Loaded automatically
├─ OPENROUTER_MODEL=anthropic/...    ← Loaded automatically
├─ ANTHROPIC_API_KEY=sk-ant-...      ← Available for future use
├─ OPENAI_API_KEY=sk-...             ← Available for future use
└─ GOOGLE_API_KEY=...                ← Available for future use
```

When you run `python cli.py`:
1. ✓ `.env` file is read
2. ✓ API keys are loaded into memory
3. ✓ No prompting for credentials
4. ✓ Just choose model and paper

---

## File Structure Now

```
paper-analysis-system/
├── .env.example               ← Template (do not edit)
├── .env                       ← YOUR configuration (copy of template + your keys)
│
├── cli.py                     ← Interactive menu
├── orchestrator_working.py    ← API orchestrator
├── workflow_manager.py        ← Workflow helper
├── detect_model.py            ← Model detection
│
├── papers/                    ← Put your papers here
├── results/                   ← Analysis outputs (auto-created)
├── agents/                    ← Analysis prompts (don't edit)
│
├── START_HERE.md             ← Quick start (read after setup)
├── SETUP_ENV.md              ← .env detailed guide
├── QUICK_REFERENCE.md        ← Command reference
├── README.md                 ← Full documentation
└── ... other docs ...
```

---

## Next Steps After Setup

### 1. Place Your First Paper
```bash
cp /path/to/research_paper.pdf papers/
```

### 2. Run Analysis
```bash
python cli.py
# Follow the menu prompts
```

### 3. View Results
```bash
# Results appear in: results/research_paper{date}{model}/
cat results/research_paper*/final_synthesis.md
```

### 4. Use Public Digests
Look in `final_synthesis.md` Part 3:
- English digest (ready for Twitter/Medium)
- Polish digest (ready for Polish social media)

Both are publication-ready!

---

## OpenRouter Models (9 Featured)

When you select OpenRouter in CLI, you see:

```
1. Claude 3.5 Sonnet     → Best quality
2. GPT-4o                → Multimodal excellence
3. GPT-5.1               → Latest GPT
4. Gemini 3 Pro Preview  → Google latest
5. Grok Code Fast        → Code analysis
6. Kimi K2 Thinking      → Extended reasoning
7. Qwen 3 VL             → Multimodal
8. MiniMax M2            → Cost-effective
9. GPT OSS 120B          → Free/open-source
```

Just type the number and press Enter!

---

## Troubleshooting Setup

### "nano: command not found"
Use a different editor:
```bash
code .env          # VS Code
vim .env           # Vim
open .env          # macOS default editor
```

### ".env file not found after creating"
Make sure you're in the right directory:
```bash
pwd  # Should output: paper-analysis-system
ls .env  # Should exist
```

### "API key not being loaded"
Check `.env` format:
```bash
cat .env
# Should look like:
# OPENROUTER_API_KEY=sk-or-v1-abc123...
# Not: OPENROUTER_API_KEY = sk-or-v1-abc123... (no spaces!)
```

### "Still asked for API key"
`.env` format is likely wrong. Check:
1. No spaces around `=`
2. Key starts immediately after `=`
3. Value is not quoted (e.g., `key=value` not `key="value"`)

---

## Security Checklist

✓ `.env` is in `.gitignore` - won't be committed
✓ API keys are only in `.env` - not in code
✓ Environment variables don't override `.env` - local only
✓ Safe to keep `.env` in project directory
✓ Never share `.env` file with others

---

## Common Questions

**Q: Do I need all API keys?**
A: No, just one. Start with OpenRouter.

**Q: Can I add more API keys later?**
A: Yes, just edit `.env` and add more lines.

**Q: What if I want to use different model?**
A: CLI menu will let you choose when you run `python cli.py`.

**Q: Is `.env` safe?**
A: Yes, it's in `.gitignore` and only local to your machine.

**Q: Do I set environment variables too?**
A: No, just `.env`. Environment variables still work but `.env` is cleaner.

**Q: Can I use `.env` with scripts?**
A: Yes, both `cli.py` and `orchestrator_working.py` read it automatically.

---

## Quick Reference Commands

### Setup (First Time)
```bash
cd paper-analysis-system
cp .env.example .env
nano .env  # Add your API key
```

### Run Analysis (Every Time After)
```bash
python cli.py
```

### Direct Command (Alternative)
```bash
python orchestrator_working.py papers/your_paper.pdf
```

### View Results
```bash
cat results/your_paper*/final_synthesis.md
```

### Add More Papers
```bash
cp /path/to/paper.pdf papers/
```

### Check Setup
```bash
grep OPENROUTER_API_KEY .env  # Should show your key (partially masked is OK)
python cli.py  # Should load without prompting
```

---

## What's Different Now

| Before | After |
|--------|-------|
| ❌ Claude Code only | ✅ Terminal/IDE anywhere |
| ❌ Manual env vars | ✅ `.env` file |
| ❌ Limited to Claude | ✅ 200+ models via OpenRouter |
| ❌ API key each time | ✅ Set once in `.env` |
| ❌ Complex setup | ✅ 5-minute setup |

---

## Documentation Map

| Document | Purpose | Read When |
|----------|---------|-----------|
| **FINAL_SETUP.md** | Complete setup | NOW (this file) |
| **START_HERE.md** | Quick start | After setup, before first run |
| **SETUP_ENV.md** | `.env` detailed guide | Need detailed `.env` help |
| **QUICK_REFERENCE.md** | Command reference | Want quick command lookup |
| **README.md** | Full documentation | Need comprehensive info |
| **OPENROUTER_SETUP.md** | OpenRouter specifics | Using OpenRouter models |

---

## Timeline

```
5 min:   Get API key (OpenRouter recommended)
2 min:   Create .env file
1 min:   Test python cli.py
1 min:   Place your paper in papers/
∞        Analyze papers without setup!
```

---

## Ready? Start Here:

### First Time Ever:
```bash
cd paper-analysis-system
cp .env.example .env
nano .env  # Paste your API key
python cli.py
```

### Every Time After:
```bash
python cli.py
```

---

## Success! 🎉

You now have:
- ✅ Multi-model support (Claude, OpenAI, Gemini, OpenRouter)
- ✅ Persistent API key storage (`.env`)
- ✅ Interactive CLI menu
- ✅ Professional setup
- ✅ Ready to analyze papers with any model

**Questions?** See `START_HERE.md` or `README.md`

**Ready?** → `python cli.py`
