# Public Digest Guide

The paper analysis system now generates **two outputs** for each analyzed paper:

1. **Technical Synthesis** - Rigorous academic analysis for deep understanding
2. **Public Digest** - Accessible summaries in English and Polish for social media and articles

## Purpose

The Public Digest transforms complex research papers into engaging, skeptical narratives suitable for:
- Social media posts (LinkedIn, Twitter/X, Facebook)
- Blog articles
- Newsletter content
- General audience publications

## Target Audience

**Primary:** General Polish public
- Not AI/tech specialists
- May not be deeply interested in AI
- Value surprising insights and critical thinking
- Appreciate slightly subversive perspectives

**Secondary:** International general audience (English version)

## Output Format

Each analysis produces:

```
results/{paper_id}/
├── agent_1_output.json through agent_6_output.json
├── final_synthesis.md
│   ├── PART 1: Technical Synthesis (for researchers/experts)
│   └── PART 2: Public Digest
│       ├── English Version (200-300 words)
│       └── Polish Version (200-300 words)
```

## Public Digest Structure

### 1. Hook (1-2 sentences)
**Goal:** Grab attention with the most surprising finding

**Good examples:**
- "The AI passed the test. But it only worked because researchers carefully worded every question."
- "This 'breakthrough' falls apart when you change a single word in the prompt."
- "The paper claims 95% accuracy. They forgot to mention it fails on real-world examples."

**Bad examples (avoid):**
- "Researchers developed a new AI system..."
- "This paper presents a novel framework..."
- "Scientists made progress in understanding..."

### 2. Context (2-3 sentences)
**Goal:** Explain what this is about and why it exists

- What problem were researchers trying to solve?
- Why should anyone care?
- Keep it simple and relevant

### 3. Key Finding (3-4 sentences)
**Goal:** Explain what they actually found

- Use concrete examples, not abstractions
- Show, don't just tell
- Use numbers and specifics
- Explain in plain language

### 4. The Catch (3-4 sentences)
**Goal:** Be skeptical - what's hidden or problematic?

- What limitations weren't mentioned?
- What should make readers skeptical?
- How might results be misleading?
- What's missing from the picture?

### 5. So What? (2-3 sentences)
**Goal:** Connect to real life

- Why should someone in Poland care?
- What's the broader implication?
- How might this affect real people?
- Is this actually useful or just academic?

### 6. Bottom Line (1-2 sentences)
**Goal:** Final honest assessment

- Is this significant, overhyped, or somewhere in between?
- What's your verdict?
- Be direct and honest

## Writing Guidelines

### Language Simplicity

**DO:**
- Use short sentences (10-15 words average)
- Use active voice: "Researchers tested..." not "It was tested..."
- Use concrete nouns: "chatbot", "test", "example" not "system", "paradigm", "framework"
- Explain technical terms: "prompts (the questions you give to AI)"
- Use analogies: "It's like asking someone to solve math but only giving them half the numbers"

**DON'T:**
- Use jargon: methodology, paradigm, framework, leverage, utilize
- Use passive voice: "it was found that..."
- Use abstractions: "the methodology demonstrates..."
- Assume technical knowledge
- Use acronyms without explanation

### Tone

**Characteristics:**
- **Skeptical**: Question claims, highlight gaps
- **Honest**: Don't oversell weak papers
- **Curious**: Show genuine interest in understanding
- **Accessible**: Talk to readers as peers, not students
- **Slightly subversive**: Challenge authority, question hype
- **Concrete**: Always use specific examples

**Example tone shifts:**

Academic → Public:
- "The methodology leverages a novel paradigm" → "They used a new approach"
- "Results demonstrate significant improvements" → "Scores went up by 5%"
- "The framework exhibits robustness" → "It works, but only in specific conditions"

## Polish Translation Guidelines

### Key Principles

1. **Natural, not literal**: Translate meaning, not words
2. **Cultural adaptation**: Use Polish idioms and references
3. **Maintain skepticism**: Keep the questioning tone
4. **Technical terms**:
   - Keep English if commonly used: "prompt", "AI", "benchmark"
   - Translate if Polish term is common: "model językowy" (language model)
   - Explain if necessary: "prompt (polecenie dla AI)"

### Polish Style Notes

- Use conversational Polish, not formal/academic
- Shorter sentences work well in Polish too
- Polish readers appreciate directness and skepticism
- Avoid literal translations of English idioms
- Use "ty" (informal you) tone when appropriate

### Example Translations

**English:** "The AI passed the test. But here's what they didn't tell you..."

**Bad Polish (literal):** "AI zdało test. Ale tutaj jest to, co oni ci nie powiedzieli..."

**Good Polish (natural):** "AI zaliczyło test. Ale badacze przemilczeli pewien szczegół..."

**English:** "Turns out, it only works if you phrase the question exactly right."

**Bad Polish:** "Okazuje się, że to tylko działa jeśli sformułujesz pytanie dokładnie poprawnie."

**Good Polish:** "Działa tylko wtedy, gdy pytanie jest zadane w idealny sposób."

## Content Focus

### What Makes a Good Public Digest?

**✓ Emphasize:**
- Surprising or counterintuitive findings
- Gaps between claims and reality
- Hidden limitations or problems
- Practical implications for real people
- Why someone should be skeptical
- Concrete, specific examples
- Honest assessment of significance

**✗ Avoid:**
- Technical minutiae
- Academic writing style
- Uncritical acceptance of claims
- Abstract descriptions
- Jargon and acronyms
- Bullet-point lists
- Hype and overselling

### Finding the Story

Ask yourself:
1. What would genuinely surprise a non-expert?
2. What's hidden that shouldn't be?
3. What's the gap between the headline and the reality?
4. How does this affect real people's lives?
5. What should make someone skeptical?
6. What's actually new versus repackaged?

## Examples

### Example 1: Weak Paper with Overhyped Claims

**Hook:** "This AI can supposedly detect emotions. It can't even tell if you're smiling."

**Context:** "Researchers claim their system reads human emotions from text with 90% accuracy. Companies want to use it for customer service."

**Key Finding:** "They tested it on clean, labeled text from movie reviews. When people wrote 'I'm happy,' it correctly identified happiness. Groundbreaking, right?"

**The Catch:** "But real conversations are messy. People use sarcasm. They're indirect. The system fails on actual customer emails. The researchers only tested it on simplified examples."

**So What?:** "If companies deploy this, they'll misread frustrated customers as satisfied ones. That's not just useless—it's harmful."

**Bottom Line:** "The paper oversells. The tech isn't ready. Don't believe the hype."

### Example 2: Solid Paper with Important Limitations

**Hook:** "Turns out, ChatGPT's medical advice changes based on how you ask."

**Context:** "Doctors wanted to know if AI could help with diagnoses. Researchers tested whether ChatGPT gives consistent medical recommendations."

**Key Finding:** "Same patient, same symptoms, different wording—and the AI gave opposite advice. 'My head hurts' got one answer. 'I have a headache' got a different one."

**The Catch:** "The paper shows AI isn't reliable for medical use. But buried in the fine print: the researchers only tested in English. No data on other languages where it's already being used."

**So What?:** "People in Poland are already using ChatGPT for health questions. This paper shows why that's dangerous—and it might be even worse in Polish."

**Bottom Line:** "Important research, but incomplete. We need more data before anyone trusts AI with their health."

## Agent Architecture & Prompt Design

The system uses 8 specialized agents in a pipeline. Each agent has a narrow focus enforced by prompt techniques that counteract known LLM weaknesses. This section explains what each agent does, why it exists, what prompt techniques it uses, and what effect they achieve.

### Pipeline Overview

```
Paper → Agent 0 (Router) → Agents 1-6 (parallel) → Agent 7 (Synthesis) → Output
```

Every agent receives a shared 400-word summary from Agent 0 (shared context), ensuring all agents analyze the same paper interpretation. Agents 1-6 can run in parallel (up to 3 concurrent) because they are independent lenses — none depends on another's output.

### Agent 00 — Orchestrator & Summarizer

**Role in pipeline:** First agent. Reads the full paper, classifies it, prepares shared context for all downstream agents.

**What it does:**
1. Detects paper type from abstract and keywords (LLM_EVAL, COMPUTER_VISION, TRADITIONAL_ML, SYSTEMS, THEORY, OTHER)
2. Creates a structured 400-word summary shared with all downstream agents
3. Extracts relevant sections based on paper type (methods, results, prompts, appendix)
4. Makes routing decisions — which agents should run

**Key prompt techniques:**

- **Type-specific section extraction.** The prompt maps each paper type to specific sections to extract. An LLM_EVAL paper gets a prompts section extracted; a COMPUTER_VISION paper gets architecture details instead. This prevents downstream agents from searching the full paper for information that may not exist. *Effect:* Reduces hallucination risk — agents receive only sections relevant to their task.

- **Routing logic with "better safe than sorry" fallback.** For known types (CV, SYSTEMS, THEORY), Agent 2 (prompts) is skipped because these papers typically don't contain LLM prompts. But for type OTHER, Agent 2 always runs. *Effect:* Prevents two failure modes — wasting tokens on irrelevant analysis AND missing prompts in papers that don't fit neat categories.

- **Confidence levels (high/medium/low).** The orchestrator must rate its own classification confidence. *Effect:* Downstream agents and the synthesis can weight their conclusions accordingly. A "low confidence" classification signals that Agent 7 should be cautious about type-specific conclusions.

- **Metrics preservation in summary.** The prompt explicitly requires "specific numbers/metrics" in the summary. *Effect:* Without this, the 400-word summary would default to vague language ("results were promising"), and all downstream agents would inherit that vagueness. With it, agents receive "F1=0.96 on FaceForensics++" and can do meaningful analysis.

**What we get:** A shared context that synchronizes all agents' understanding of the paper, prevents agents from interpreting the same paper differently, and routes analysis efficiently based on paper type.

---

### Agent 1 — Methodology & Representation

**Role in pipeline:** First analytical lens. Examines HOW the research was conducted and whether the experimental design maps to reality.

**What it does:**
1. Maps every entity in the paper (nodes, agents, datasets, labels) to what it represents in the real world
2. Documents the experimental procedure step by step
3. Extracts ALL numerical results verbatim
4. Analyzes visual elements (tables, figures, diagrams) for methodological clarity
5. Identifies mismatches between what is measured and what is claimed

**Key prompt techniques:**

- **"Do not summarize the entire paper."** Opens the prompt. Without this instruction, the agent would default to writing a general paper summary with a paragraph about methodology at the end. *Effect:* Forces deep, narrow analysis instead of shallow, broad coverage. The agent spends its full token budget on methodology, not on re-explaining the paper's background.

- **Entity-to-reality mapping.** The prompt requires identifying ALL entities and stating "exactly what it represents in the real world." *Effect:* Prevents the agent from accepting the paper's abstractions at face value. Instead of "the model uses node embeddings," the agent must say "node embeddings represent individual Twitter users' posting patterns, simplified to a 128-dimensional vector that discards posting frequency and temporal patterns."

- **GOOD/BAD output examples.** The prompt includes explicit examples: GOOD: "PRNU reliability breaks with multi-camera sources; 0.96→0.77 F1 collapse" vs. BAD: "Methodology has limitations with complex scenarios." *Effect:* Forces concrete, metric-dense output. LLMs default to smooth, general language. The GOOD/BAD contrast calibrates the model's verbosity level — it learns that vague statements are unacceptable and specific numbers are required.

- **"Missing visual elements" check.** The prompt asks not just to analyze existing figures, but to identify "where visual representations would clarify methodology but are absent." *Effect:* Forces the agent to think about what SHOULD exist, not just what does. This is the "identify what is MISSING" pattern — it counteracts LLMs' natural tendency to describe and confirm rather than critique.

**What we get:** A detailed map of the experimental design with all numbers preserved, all abstractions questioned, and all methodological gaps identified.

---

### Agent 2 — Prompts & Instruction Architecture

**Role in pipeline:** Specialized lens for LLM papers only. Extracts and analyzes every prompt, instruction, and example that could influence results. Runs only when Agent 0 detects LLM_EVAL or OTHER paper type.

**What it does:**
1. Extracts and quotes verbatim ALL prompts, templates, system messages, reward instructions
2. Analyzes each prompt's functional role and potential for bias/leakage
3. Evaluates prompt fragility — would small wording changes alter outcomes?
4. Extracts all input/output examples
5. Extracts prompts from visual elements (figure captions, diagram annotations, screenshots)

**Key prompt techniques:**

- **Triple labeling system (P/E/V).** Text prompts get P1, P2, P3... Examples get E1, E2, E3... Visual instructions get V1, V2, V3... *Effect:* Creates a reference system that survives the multi-agent pipeline. When Agent 7 writes the synthesis, it can say "results depend on P3 (system message forcing JSON output), causing 15% shift" — and the reader can trace back to the exact prompt. Without IDs, the synthesis would say "results depend on prompts" with no way to identify which ones.

- **"This is a critical lens. You must not lose any detail."** Explicit instruction at the top. *Effect:* Overrides the model's default behavior of summarizing and condensing. For prompt analysis, completeness matters more than brevity — a missed prompt could be the one that explains unexpected results.

- **Sensitivity assessment with mandatory metrics.** The prompt requires evaluating "how fragile each prompt is" AND providing a sensitivity level (High/Medium/Low) with specific metrics. Example: "Prompt wording 'explain your reasoning' vs 'answer briefly' caused 15% performance shift." *Effect:* Turns a qualitative judgment ("prompts matter") into a quantitative finding that Agent 7 can use in the synthesis. Without the metric requirement, the agent would write "prompts are sensitive" — useless for the final report.

- **"Missing or opaque instructions" section.** Explicitly asks for identification of hidden or undisclosed instructions. *Effect:* Many LLM papers omit system messages or post-processing steps that significantly affect results. This section forces the agent to flag what's NOT shown — critical for reproducibility assessment (feeds into Agent 5's work).

- **Conditional execution (routing).** Agent 2 only runs for LLM_EVAL and OTHER papers. For CV, SYSTEMS, THEORY — it's skipped entirely. *Effect:* Prevents two problems: (1) hallucination — an agent forced to analyze prompts in a paper with no prompts will invent them, and (2) wasted tokens — running Agent 2 on a computer vision paper burns API credits for no value.

**What we get:** A complete, labeled catalog of every instruction that could influence the paper's results, with sensitivity metrics that feed directly into the synthesis.

---

### Agent 3 — Benchmarks & Task-Ecology

**Role in pipeline:** Evaluates WHETHER the tests actually measure what authors claim. Examines benchmark validity, task realism, and metric appropriateness.

**What it does:**
1. Identifies all datasets and benchmarks, describes their construction
2. Determines if tasks are synthetic/toy/lab-like/realistic
3. Evaluates whether chosen metrics measure the intended phenomenon
4. Analyzes visual benchmark presentations (result tables, performance charts, heatmaps)
5. Identifies gaps between benchmark conditions and real-world conditions

**Key prompt techniques:**

- **"Task ecology" framing.** The prompt uses the term "task ecology" — not just "task description." *Effect:* Forces the agent to evaluate the task IN CONTEXT of its environment, not in isolation. A benchmark that works perfectly in a lab setting may be meaningless for real-world deployment. The ecology framing pushes the agent to ask: "Where does this task live? What surrounds it? What's missing from the environment?"

- **"Metric distortions or indirect proxies."** Explicitly asks for identification of metrics that don't measure what they claim to. *Effect:* Many papers use proxy metrics (e.g., accuracy on a balanced dataset when the real-world distribution is 99/1). Without this instruction, the agent would accept the paper's chosen metrics. With it, the agent must question whether F1 on FaceForensics++ actually indicates real-world deepfake detection capability.

- **Systematic visual benchmark extraction.** The prompt requires extracting "all benchmark comparison tables — list models, metrics, and scores systematically." *Effect:* Prevents cherry-picking. If the agent must list ALL scores from ALL tables, it will catch the score the authors buried (e.g., the 0.77 F1 on realistic data next to the 0.96 F1 on lab data).

- **GOOD/BAD calibration with cross-benchmark comparison.** GOOD: "FaceForensics++ achieves F1=0.96 but generalizes poorly; Celeb-DF F1=0.82, DFDC F1=0.77" vs. BAD: "Performance varies across benchmarks." *Effect:* Forces the agent to show the performance trajectory across benchmarks, not hide it behind a vague summary. The cross-benchmark pattern reveals generalization failures that single-benchmark reporting conceals.

**What we get:** An honest assessment of whether the paper's tests actually prove what the paper claims, with all scores preserved across all benchmarks.

---

### Agent 4 — Safety, Bias & Threat Model

**Role in pipeline:** Red team lens. Examines risks, failure modes, misuse potential, and hidden biases — everything the authors may not want to discuss.

**What it does:**
1. Identifies threat scenarios — who could misuse this, with what motive, through what vector
2. Analyzes bias at three levels: demographic, dataset, model
3. Evaluates privacy risks and data leakage pathways
4. Identifies unintended behaviors, fragility, vulnerabilities
5. Analyzes visual evidence of bias (demographic charts, performance disparity tables, example selection)
6. Flags missing mitigations — where authors fail to discuss risks

**Key prompt techniques:**

- **Actor-motive-vector framework.** The prompt doesn't ask "is this safe?" — it asks "how could the method be misused? Identify high-risk actors, incentives, and likely attack vectors." *Effect:* Transforms safety analysis from a checkbox exercise ("any risks? no") into adversarial thinking. The agent must name specific threat actors (e.g., "deepfake creators"), their incentives ("evading detection"), and attack paths ("fine-tuning on the released model weights").

- **Three-level bias decomposition.** The prompt separates bias into demographic (who's affected), dataset (what's overrepresented), and model (what's baked into architecture). *Effect:* Prevents the agent from writing "bias may exist" without specifying where. Each level requires different evidence and different mitigations. A demographic bias in test data is different from a model-level bias in embeddings.

- **Visual bias analysis — the most distinctive section.** Five sub-checks: (1) Do demographic visualizations miss groups? (2) Do performance tables hide disparities between groups? (3) Do example images reinforce stereotypes? (4) Do chart scale/color choices mask bias? (5) Where should demographic breakdowns exist but don't? *Effect:* Authors can write around bias in text, but visual evidence is harder to hide. A paper about face recognition that shows only white faces in its examples reveals a bias the text never mentions. This section forces the agent to audit the visual argument independently of the textual one.

- **Binary output decisions.** The output format requires `risk_level` (critical/high/medium/low) and `deployment_ready` (true/false). *Effect:* The agent cannot hedge. It must commit to a risk assessment. LLMs tend to write "results are mixed" or "further research is needed" — the binary forces a clear signal that Agent 7 can use in the synthesis.

- **"Missing mitigations" — final section.** After analyzing all risks, the agent must identify where "authors fail to discuss risks or protective measures." *Effect:* This is the "identify what is MISSING" pattern applied to safety. Many papers acknowledge risks briefly but propose no mitigations. This section forces the agent to flag that gap explicitly.

**What we get:** A red-team assessment with specific threat actors, quantified bias gaps, visual evidence audit, and a clear risk/deployment verdict — not a vague "risks should be considered."

---

### Agent 5 — Reproducibility & Evidence Quality

**Role in pipeline:** Auditor lens. Can an independent researcher replicate this work? Are results cherry-picked or statistically sound?

**What it does:**
1. Checks for code, data, parameters, and seeds availability
2. Evaluates baseline appropriateness and recency
3. Assesses statistical rigor — tests, confidence intervals, error bars, sample sizes
4. Audits visual statistical rigor (are error bars present? significance markers? sample sizes in captions?)
5. Identifies cherry-picking, selective reporting, or missing controls

**Key prompt techniques:**

- **Checklist-driven asset verification.** The prompt requires checking: code? data? parameters? seeds? — each as a separate item. *Effect:* Prevents vague conclusions like "reproducibility is limited." Instead, the agent must say: "Code: not released. Data: public (ImageNet). Learning rate: not specified (critical). Random seed: not provided (enables cherry-picking). Batch size: 32."

- **Visual statistical rigor audit.** Six explicit sub-checks: error bars present? Significance markers (* p<0.05)? Sample sizes (n=) reported? Full distributions shown (box/violin plots) or just means? Reproducibility details in figure captions? Missing uncertainty where it should exist? *Effect:* This catches a common pattern: authors report "significant improvements" in text but show no error bars in figures. The visual audit reveals whether the statistical claims have visual evidence or are just assertions.

- **Reproducibility score (1-5).** The agent must assign a numeric score. *Effect:* Like Agent 4's binary decisions, this prevents hedging. A score of 2 sends a clear signal to Agent 7, while "reproducibility could be improved" does not.

- **GOOD/BAD with specificity ladder.** GOOD: "No learning rate specified (critical); batch size mentioned as 32; random seed not provided (enables cherry-picking)" vs. BAD: "Hyperparameters not well documented." *Effect:* Forces the agent to list each missing item with its severity. "Critical" vs. "mentioned" vs. "not provided" gives Agent 7 material for prioritized reporting.

**What we get:** A reproducibility audit card with specific missing items, their severity, a numeric score, and visual evidence assessment — actionable for both the synthesis and for anyone trying to replicate the work.

---

### Agent 6 — Conclusions, Claims & Interpretive Scope

**Role in pipeline:** Fact-checker lens. Maps every claim to its evidence and identifies overclaims.

**What it does:**
1. Lists contributions as authors state them (verbatim)
2. Maps each claim to evidence: fully supported / partially / not supported
3. Tracks which specific figures and tables are cited as evidence for which claims
4. Identifies hype, marketing language, or exaggerated generalizations
5. Assesses practical implications and open questions

**Key prompt techniques:**

- **Evidence-to-claim mapping.** The prompt requires explicit mapping: for each claim, what evidence supports it? Which figures/tables are cited? *Effect:* Forces systematic verification instead of impressionistic reading. A paper may make 5 claims but only provide evidence for 3. The mapping reveals the gap.

- **Visual overclaim detection.** Four sub-checks: (1) Do figures exaggerate results (misleading scales, cherry-picked examples)? (2) Do text claims match what figures actually show? (3) Is there text-visual consistency? (4) Where do claims lack visual support? *Effect:* Authors sometimes write "robust results" in the conclusion while their own Figure 3 shows a 19-point F1 collapse. The visual-textual consistency check catches this disconnect.

- **Binary overclaim verdict.** Output requires `overclaims_detected: true|false` and `evidence_quality: strong|moderate|weak`. *Effect:* Same anti-hedging pattern as Agents 4 and 5. The agent must commit, giving Agent 7 a clear input.

- **GOOD/BAD with claim-evidence gap.** GOOD: "Claims 'robust deepfake detection' but only F1=0.77 on realistic data (vs 0.96 in lab); zero fairness analysis" vs. BAD: "Claims are partially supported." *Effect:* The GOOD example shows the exact pattern the agent should produce: claim in quotes, then the specific metric that contradicts it. This structure makes overclaims visible and verifiable.

**What we get:** A claim-by-claim audit with evidence grades, overclaim detection, and specific metrics showing where claims exceed what the data supports.

---

### Agent 7 — Synthesis Orchestrator

**Role in pipeline:** Final agent. Integrates all 6 agent outputs into a unified critical analysis AND produces public digests in English and Polish.

**What it does:**
1. Integrates findings from Agents 1-6 into a coherent narrative
2. Identifies cross-agent consensus (all agree), moderate confidence (majority), and contested findings (disagree)
3. Creates a technical synthesis with 9 sections (executive summary through risks & opportunities)
4. Creates public digests following the Hook → Context → Finding → Catch → So What → Bottom Line structure
5. Produces Polish version that sounds native, not translated

**Key prompt techniques:**

- **"Highlight disagreements between agents rather than forcing consensus."** Explicit instruction. *Effect:* LLMs default to harmonizing conflicting information into a smooth narrative. This instruction forces Agent 7 to preserve tensions. If Agent 1 says the methodology is sound but Agent 5 says it's not reproducible, both findings must appear — not a compromise.

- **Cross-agent consensus classification.** The prompt requires sorting findings into: high-confidence (all agents agree), moderate (majority), contested (agents disagree). *Effect:* The reader of the synthesis immediately knows which findings are robust and which are disputed. Without this, all findings look equally certain.

- **"Never discard prompt snippets or examples."** Explicit instruction about Agent 2's output. *Effect:* In a synthesis of 6 agents' outputs, there's strong pressure to simplify and drop details. This instruction protects the most easily-lost information — specific prompts and their IDs — because they're critical for understanding LLM paper results.

- **Prompt reference index.** The output format includes a reference table of all instruction IDs (P1, P2... for text, V1, V2... for visual). *Effect:* Creates a traceable chain from the synthesis back through Agent 2 to the original paper. Any reader can verify a claim about prompt sensitivity by following the ID.

- **Public digest: "Lead with the MOST surprising finding — not a boring summary."** *Effect:* Overrides the LLM default of starting with context and background. The hook must be counterintuitive or provocative. Combined with "a 15-year-old should understand it" — this forces accessible, engaging output instead of academic prose.

- **Polish version: "should sound NATURAL, not like a translation."** *Effect:* Prevents "translated English" — sentences with English structure and Polish words. The prompt requires idiomatic Polish with cultural adaptation, not word-for-word translation. Combined with examples in PUBLIC_DIGEST_GUIDE.md (showing bad literal vs. good natural Polish), this produces output that reads as if written by a Polish author.

**What we get:** A synthesis that preserves disagreements, maintains traceability through IDs, and produces two publication-ready digests — one in natural English, one in natural Polish — both with a skeptical, narrative tone.

---

### Cross-Agent Prompt Design Patterns

These patterns appear across multiple agents and form the system's defensive architecture:

| Pattern | Where used | Protects against |
|---------|-----------|-----------------|
| **GOOD/BAD output examples** | Agents 1-6 | Vague, metric-free output — forces concrete numbers and specific details |
| **"Do not summarize the entire paper"** | Agents 1-6 | Focus dilution — prevents agents from re-summarizing instead of analyzing their lens |
| **"Identify what is MISSING"** | Agents 1, 3, 4, 5, 6 | Confirmation bias — LLMs naturally describe what exists, not what's absent |
| **Binary/numeric verdicts** | Agents 4, 5, 6 | Hedging — forces clear assessments instead of "results are mixed" |
| **Shared 400-word summary** | All agents via Agent 0 | Context divergence — ensures all agents analyze the same interpretation |
| **ID labeling system (P/E/V)** | Agent 2 → Agent 7 | Information loss — preserves traceability across the multi-agent pipeline |
| **Routing / conditional execution** | Agent 0 → Agent 2 | Hallucination and wasted tokens — skips irrelevant analysis |
| **"Not a translation" instruction** | Agent 7 | Translated English structure in Polish output |

The entire system is designed around one observation: **LLMs default to being polite, general, and confirmatory.** Every prompt technique listed above is a specific countermeasure for a specific LLM weakness.

## Workflow

When Agent 7 completes analysis:

1. **Read Technical Synthesis** (for full understanding)
2. **Read Public Digest English** (for content/structure)
3. **Read Public Digest Polish** (primary output for publication)
4. **Compare versions** (ensure consistency and quality)
5. **Edit if needed** (you can adjust tone/style)
6. **Publish** (social media, articles, newsletter)

## Quality Checklist

Before publishing, verify:

- [ ] Hook is surprising/provocative, not boring
- [ ] Language is simple (15-year-old test)
- [ ] Specific examples used, not abstractions
- [ ] Skeptical perspective maintained
- [ ] Limitations/gaps clearly stated
- [ ] Relevance to Polish audience explained
- [ ] Polish version sounds natural (not translated)
- [ ] Technical terms explained or avoided
- [ ] Bottom line is honest and direct
- [ ] Length is 200-300 words

## Tips for Editing

**If the digest is too technical:**
- Remove jargon
- Add explanations
- Use analogies
- Simplify sentence structure

**If the digest is too dry:**
- Lead with a stronger hook
- Add concrete examples
- Sharpen the skeptical angle
- Make "the catch" more prominent

**If the Polish sounds translated:**
- Rewrite problem sentences from scratch
- Use Polish idioms naturally
- Check if informal tone works
- Read out loud to test naturalness

## Common Mistakes to Avoid

1. **Starting with boring context** instead of a hook
2. **Using academic language** from the paper
3. **Being too polite/uncritical** about weak papers
4. **Forgetting to explain why someone should care**
5. **Translating Polish literally** instead of naturally
6. **Hiding limitations** in technical language
7. **Making it too long** (keep to 200-300 words)
8. **Using bullet points** instead of narrative flow

## Success Metrics

A good public digest should:
- Make someone want to read it (engaging hook)
- Teach something surprising (counterintuitive insight)
- Make someone think critically (skeptical perspective)
- Be shareable (relevant to general audience)
- Feel honest (not hype or overselling)
- Work on social media (right length, clear structure)
