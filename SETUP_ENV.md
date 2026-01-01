# Setup Guide - Using .env File (Recommended)

**One-time setup with persistent API keys - never enter credentials again**

---

## Why Use .env File?

✅ **Set it once, use it forever**
✅ **No more copying/pasting API keys**
✅ **Works for all models (Claude, OpenAI, Gemini, OpenRouter)**
✅ **Safe - `.env` is in `.gitignore`**
✅ **Professional practice**

---

## Quick Setup (2 Minutes)

### Step 1: Copy Template
```bash
cd paper-analysis-system
cp .env.example .env
```

### Step 2: Edit `.env`
```bash
# Edit with your favorite editor
nano .env
# or
code .env
# or
vim .env
```

### Step 3: Add Your API Key

**For OpenRouter (Recommended):**
```bash
# Change this:
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# To this (paste your actual key):
OPENROUTER_API_KEY=sk-or-v1-abc123xyz...
```

### Step 4: Save and Done!

Now whenever you run:
```bash
python cli.py
```
or
```bash
python orchestrator_working.py papers/paper.pdf
```

The API key is loaded **automatically** from `.env`. No need to set environment variables!

---

## Complete `.env` File Examples

### Option A: OpenRouter Only (Recommended)
```bash
# OpenRouter (RECOMMENDED - 200+ models)
OPENROUTER_API_KEY=sk-or-v1-your-actual-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

### Option B: OpenRouter + Claude Direct
```bash
# OpenRouter
OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# Claude Direct (Anthropic API)
ANTHROPIC_API_KEY=sk-ant-your-key
CLAUDE_MODEL=claude-opus-4-20250514
```

### Option C: All Providers (Power User)
```bash
# OpenRouter
OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# Claude Direct
ANTHROPIC_API_KEY=sk-ant-your-key
CLAUDE_MODEL=claude-opus-4-20250514

# OpenAI
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-4-turbo

# Google Gemini
GOOGLE_API_KEY=your-key
GEMINI_MODEL=gemini-2.0-flash-exp
```

---

## How It Works

### Before (Manual Each Time):
```bash
# ❌ Have to set EVERY time
export OPENROUTER_API_KEY="sk-or-v1-..."
export OPENROUTER_MODEL="anthropic/claude-3.5-sonnet"
python cli.py
```

### After (.env File):
```bash
# ✅ Just run - keys loaded from .env automatically
python cli.py
```

---

## Step-by-Step: Getting OpenRouter API Key

### 1. Visit OpenRouter
Go to: https://openrouter.ai/keys

### 2. Sign Up (if needed)
- Click "Sign in with Google" or email
- Verify your account

### 3. Create New API Key
- Click "Create New Key"
- Copy the key (starts with `sk-or-v1-`)

### 4. Paste in `.env`
```bash
OPENROUTER_API_KEY=sk-or-v1-[paste-your-key-here]
```

### 5. Save
That's it! You're done.

---

## File: `.env` Location

Place the `.env` file in the **root** of paper-analysis-system:

```
paper-analysis-system/
├── cli.py
├── orchestrator_working.py
├── .env                 ← Create here
├── .env.example         ← Copy from here
├── papers/
├── results/
└── agents/
```

---

## Verify Setup Works

### Test 1: Check `.env` is Loaded
```bash
python3 << 'EOF'
import os
from pathlib import Path

# Simulate what cli.py does
def load_env_file():
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        if key not in os.environ:
                            os.environ[key] = value

load_env_file()

# Check if keys were loaded
if os.environ.get("OPENROUTER_API_KEY"):
    print("✓ OPENROUTER_API_KEY loaded from .env")
else:
    print("✗ OPENROUTER_API_KEY not found")

if os.environ.get("OPENROUTER_MODEL"):
    print("✓ OPENROUTER_MODEL loaded from .env")
else:
    print("✗ OPENROUTER_MODEL not found")
EOF
```

### Test 2: Run CLI and See If It Works
```bash
python cli.py
```

If `.env` is set up correctly, you won't be asked to paste API keys!

---

## Changing Models Later

### Option 1: Edit `.env`
```bash
nano .env
# Change OPENROUTER_MODEL to different model
# Save
```

Then run:
```bash
python cli.py
```

### Option 2: Use CLI Menu
```bash
python cli.py
```

The CLI will use `.env` as default but allow you to choose different models/providers.

---

## Security Notes

### ✅ Safe
- `.env` is in `.gitignore` by default
- Never committed to git
- Only loaded locally
- Environment variables won't override `.env`

### ⚠️ Precautions
- Don't share `.env` file
- Don't commit to git
- Keep API keys private
- Rotate keys if compromised

### Command to Verify `.env` Not Tracked
```bash
git status
# Should NOT show .env file
```

---

## Troubleshooting

### ".env file not found"
→ Make sure you're in the correct directory:
```bash
cd paper-analysis-system
ls -la .env
```

### "API key still not being loaded"
→ Check `.env` format:
```bash
cat .env
# Should look like:
# OPENROUTER_API_KEY=sk-or-v1-abc123...
# OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

### "Still being asked for API key"
→ `.env` file exists but format is wrong. Check:
```bash
# Verify no spaces around =
OPENROUTER_API_KEY=sk-or-v1-...  # ✓ Correct
OPENROUTER_API_KEY = sk-or-v1-...  # ✗ Wrong (spaces)
```

### "CLI still prompting for API key"
→ Verify `.env` is in the right place:
```bash
pwd
# Should output: paper-analysis-system
ls .env
# Should exist
```

---

## Advanced: Override .env with Environment Variable

Even if you have `.env`, you can override it with environment variables:

```bash
# .env has one key, but I want to use a different one temporarily
export OPENROUTER_API_KEY="sk-or-v1-different-key"
python cli.py
# Will use the environment variable (not .env)
```

This is useful for:
- Testing different API keys
- Using different accounts
- CI/CD pipelines

---

## Complete Workflow Now

### First Time (One-time setup):
```bash
# 1. Copy template
cp .env.example .env

# 2. Edit and add your OpenRouter key
nano .env

# 3. Done!
```

### Every Time After (Forever):
```bash
# Just run - no manual API key entry needed
python cli.py

# Or direct command
python orchestrator_working.py papers/your_paper.pdf
```

---

## FAQ

**Q: Do I need all the API keys?**
A: No, just one. Add whichever provider you want to use.

**Q: Can I use multiple providers?**
A: Yes! Add them all to `.env` and the CLI will let you choose.

**Q: What if I want to add more API keys later?**
A: Just edit `.env` and add new keys. No restart needed.

**Q: Is `.env` safe to keep in the directory?**
A: Yes, it's in `.gitignore` and never committed. But don't share it.

**Q: Can I use `.env` with shell scripts?**
A: Yes, both `cli.py` and `orchestrator_working.py` load it automatically.

---

## Next Steps

1. **Create `.env`:**
   ```bash
   cp .env.example .env
   ```

2. **Add your OpenRouter key:**
   ```bash
   nano .env
   ```

3. **Run without credentials:**
   ```bash
   python cli.py
   ```

4. **Done!** Analyze papers anytime without entering API keys.

---

## Recap

| Before | After |
|--------|-------|
| Set env vars each time | Set once in `.env` |
| Copy/paste API key | Load automatically |
| Error-prone | Clean and safe |
| Manual setup | One-time setup |

**Time to set up:** 2 minutes
**Time saved per use:** 30 seconds × ∞ uses = ∞!

---

**Ready?** Start with: `cp .env.example .env`
