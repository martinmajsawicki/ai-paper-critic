# Phase 2 — refactor pipeline'u dla długich paperów

**Status:** plan, niewdrożony.
**Faza 1** (maj 2026, wdrożona): przywrócenie listopadowych prompty + 5 systemowych fix-ów + naprawa parsera. Patrz `PROMPTS_HISTORY.md`.
**Faza 2** (do zrobienia): refactor architektury wywołań, żeby długie papery działały bez skracania prompty.

## Problem do rozwiązania

Listopadowe prompty mają strukturę produkującą głęboką krytykę, ale:
- Przy paperach 30+ stron output truncuje się (token limit per call).
- Quality degradation po ~6K tokens output (model gubi wątek).
- Łączny koszt per run rośnie z długością papera × 7 agentów.

Skracanie prompty (wersja marcowa) pogorszyło jakość bez rozwiązania problemu długości. Faza 2 to architektura, nie kosmetyka.

## Trzy zmiany architektoniczne

### 2A. Two-pass per agent

Każdy z agentów 1, 3, 5, 6 dzieli pracę na dwa wywołania.

**Pass 1: Fact extraction (krótki output, 1-2K tokens)**
- Wyciąga listy: entities, datasets, n samples, p-values, claims-with-locations, prompts-with-text
- Output JSON deterministyczny, mała szansa truncation
- Brak krytyki, tylko ekstrakt

**Pass 2: Critique (krótki output, 1-2K tokens)**
- Input: `paper_summary.txt` + sekcja agenta + facts.json z passu 1
- Output: tylko critical findings z literalnymi cytatami
- Każdy finding referuje do faktu z passu 1

**Korzyści:**
- Każde wywołanie krótkie, brak truncation.
- Pass 1 deterministyczny i tani; można cache'ować i reużyć między agentami (np. pass 1 agent 1 może dać dane dla passu 2 agent 6).
- Pass 2 widzi tylko fakty, nie cały paper, więc krytyka skupiona.
- Łączny koszt nieznacznie wyższy niż obecnie (dwa krótkie wywołania ≈ jedno długie).

**Implementacja w orchestrator.py:**
- `run_agent_two_pass(agent_number, paper_content, ...)` — nowa funkcja
- Każdy z prompty agentów 1, 3, 5, 6 dzieli się na `agent_X_pass1.md` i `agent_X_pass2.md`
- `prepare_outputs_for_synthesis` widzi tylko output passu 2

**Agentów 2 i 4 nie dzielimy** — agent 2 z definicji wymaga ekstrakcji + analizy w jednym przebiegu (verbatim quotes są już ekstraktem); agent 4 jest krótki bo ma listę checklistową COI.

### 2B. Strict section-aware loading

Obecnie orchestrator czasem podaje agentom cały paper (gdy summary jest za krótki). Wymóg: każdy agent dostaje **wyłącznie** swoje sekcje.

| Agent | Sekcje (verbatim) | Plus |
|---|---|---|
| 1 methodology | paper_methods.txt + paper_abstract.txt | facts.json (jeśli pass 2) |
| 2 prompts | paper_prompts_section.txt + paper_appendix.txt + paper_methods.txt | - |
| 3 benchmarks | paper_results.txt + tables_extracted.txt | facts.json |
| 4 safety | paper_summary.txt + paper_conclusion.txt + author_affiliations.txt | - |
| 5 reproducibility | paper_methods.txt + paper_appendix.txt | facts.json |
| 6 conclusions | paper_abstract.txt + paper_conclusion.txt + paper_results.txt | agent_1-5_outputs.json (dla limitations cross-ref) |
| 7 synthesis | paper_summary.txt + 6 × agent_X_output.json | - |

**Implementacja:**
- `create_agent_task_prompt` w orchestrator.py musi mieć whitelist sekcji per agent
- Twardy refuse jeśli próbuje wyjść poza whitelist (test akceptacyjny: paper > 20 stron, każdy agent dostaje < 8K tokens input)

### 2C. Synthesis dwustopniowa

Obecny agent 7 robi technical synthesis + public digest w jednym wywołaniu. Output rozprasza fokus.

**Pass A: Technical synthesis**
- Input: 6 × `top_findings` + 6 × `critical_issues` + `paper_summary.txt` (nie pełne outputy)
- Output: structured technical_synthesis JSON z rankingiem
- Krótki, ~1500 tokens

**Pass B: Public digest**
- Osobne wywołanie, osobny prompt
- Input: tylko output passu A + `paper_summary.txt` + krótki context o targecie (Polish audience)
- Output: angielski + polski digest po ~250 słów

Korzyści:
- Każde wywołanie ma prostszy fokus, lepszą jakość.
- Polski digest może być na innym modelu niż angielski (polski model dla naturalnego języka, np. Bielik lub Polski LLaMA).

## Plan wdrożenia (kolejność)

1. **Spike: section-aware whitelist enforcement.** Najmniejsza zmiana. Zmodyfikować `create_agent_task_prompt`, żeby twardo ograniczał content per agent. Test: rerun brodeur, sprawdzić czy nadal działa. ~2 godziny pracy.

2. **Two-pass dla agenta 1.** Pojedynczy agent jako pilot. `agent_1_pass1.md` (extraction) + `agent_1_pass2.md` (critique). Modyfikacja `run_agent` na `run_agent_two_pass` (z fallbackiem one-pass dla pozostałych). Test akceptacyjny: brodeur agent 1 znajduje n=2 lekarzy + adjudicators=authors. ~4 godziny.

3. **Two-pass dla agentów 3, 5, 6.** Po sukcesie pilota. ~6 godzin razem.

4. **Synthesis split (Pass A + B).** ~3 godziny.

5. **Test akceptacyjny pełny.** Rerun brodeur, sprawdzić listę 9 zarzutów z `PROMPTS_HISTORY.md`. Jeśli >= 5/9, faza 2 sukces. Jeśli < 5/9, cofnąć do fazy 1.

Razem: ~15-20 godzin pracy. Można rozłożyć na tydzień.

## Co NIE robić

- **Nie rozważać hybrydy funkcjonalno-tematycznej** (wcześniej zasugerowanej, potem odrzuconej jako overengineered). Tematyczny podział z konkretnymi podpytaniami + wymóg cytowania wystarczy.
- **Nie wprowadzać deterministycznego fact extractora** (osobny komponent Python z PDF parserem) zanim two-pass nie udowodni że to potrzebne. Pass 1 deterministyczny w LLM-ie może wystarczyć.
- **Nie wprowadzać triangulacji modelowej** (Gemini + Claude równolegle) zanim faza 2 nie ustabilizuje się. Triangulacja podwaja koszt; jeśli faza 2 nie przeszła testu akceptacyjnego, triangulacja nie pomoże.

## Test akceptacyjny po fazie 2

Pipeline puszczony na `papers/brodeur-2412.10849-preprint.pdf` musi znaleźć minimum 5 z tych 9 zarzutów (z `PROMPTS_HISTORY.md`):

1. n=2 lekarzy w real-world ER baseline
2. Landmark Diagnostic Cases p>0.05 we wszystkich porównaniach
3. Lekarz+GPT-4 = GPT-4 sam (deferral signal)
4. Cannot-miss diagnoses NS vs lekarze
5. Probabilistic reasoning: o1 podobny do GPT-4
6. Adjudykatorzy = autorzy
7. Microsoft Corp + Azure jako COI
8. Tytuł osłabiony przy peer review
9. Overordering w tabeli 2

Każdy znaleziony zarzut musi być w `final_synthesis.md` lub w jednym z `agent_X_output.md`, z literalnym cytatem z paperu.

## Dla potomnych

Jeśli kolejny refactor pipeline'u jest kuszący, **najpierw przeczytaj `PROMPTS_HISTORY.md`**. Skracanie prompty bez fix-a fazy 2 to powtórzenie marcowej porażki.
