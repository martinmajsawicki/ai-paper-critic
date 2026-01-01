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
