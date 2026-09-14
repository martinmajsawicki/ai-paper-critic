# Case study — diagnoza pipeline'u na paperze Brodeur et al. (Science 2026)

> **Cel tego dokumentu:** zachować kompletną analizę, która stała za fazą 1 refactoru pipeline'u (`PROMPTS_HISTORY.md`, `PHASE_2_REFACTOR_PLAN.md`) z maja 2026. Dokument służy jako dowód przyczyn i jako podręcznik diagnostyczny dla podobnych problemów w przyszłości.
>
> **Paper:** Brodeur et al., *"Performance of a large language model on the reasoning tasks of a physician"*, Science 2026 (preprint arXiv 2412.10849, *"Superhuman performance..."*).
>
> **Run:** `results/brodeur-241210849-preprint_09052026_Gemini/`

## 1. Co pipeline produkował vs co powinien był produkować

### 1.1 Strukturalnie: wszystko działało

Run wyprodukował 8 plików (orchestrator + agenty 1-6 + final_synthesis), zgodnie z innymi udanymi runami (Mirage, METR, Vending-Bench, laban). Brak jakichkolwiek runtime errors.

### 1.2 Merytorycznie: dwa rodzaje porażki

**Porażka A: halucynacje faktów.**

Agenty 1 i 6 niezależnie napisały, że paper używał "physician-curated EHR data" / "human-curated, finalized EHR data". Paper explicit deklaruje przeciwnie:

> *"Each touchpoint consisted of unique data drawn directly from the EHR. At triage, nurse-recorded data included sex, age, chief complaint, presumptive diagnosis..."* (Methods §9)

> Co-senior author Adam Rodman w press release: *"The model is literally just processing data as it exists in the health record. We didn't pre-process the data at all."*

Czyli: dwóch agentów zhalucynowało, że paper robi coś, co paper explicit deklaruje, że NIE robi. Halucynacja przeciwko własnemu wyróżnikowi paperu. Ten sam typ halucynacji w runie laban (Gemini wymyślił "Claude 4.6 Opus" i "GPT-5.4" jako modele testowane, gdy paper testował inne).

**Porażka B: pominięcie najmocniejszych zarzutów.**

Pipeline nie znalazł żadnego z dziewięciu krytycznych ustaleń, które dało się wyciągnąć z paperu po dokładnej lekturze:

| # | Zarzut | Lokalizacja w paperze |
|---|---|---|
| 1 | Real-world ER baseline ma n=2 lekarzy (sztandarowy eksperyment) | Methods §9 |
| 2 | Landmark Diagnostic Cases p=0.7 / 0.076 / 0.055 — wszystkie nieistotne, mimo że abstract twierdzi "superhuman in all experiments" | Results, Figure 5B |
| 3 | Lekarz+GPT-4 (41%) = GPT-4 sam (42%) — sygnał deferral, nie augmentacji | Results §X (Grey Matters) |
| 4 | Cannot-miss diagnoses NS vs lekarze (klinicznie najważniejsza miara, gdzie AI nie wygrał) | Figure 4B |
| 5 | Probabilistic reasoning: o1 ≈ GPT-4 (brak "skoku generacyjnego") | Discussion |
| 6 | Adjudykatorzy (Z.K., A.R., E.B.L., P.J.) są autorami papera | Methods + Title page |
| 7 | Microsoft Corp afiliacja co-autora + "private Azure API" jako infrastruktura | Title page + Methods §6 |
| 8 | Tytuł osłabiony przy peer review ("Superhuman" → "Performance") | Preprint vs Science |
| 9 | Overordering w tabeli 2 (case 30-2023: 20 testów zaproponowanych zamiast 1) | Tabela 2 |

Pipeline produkował zamiast tego **generic concerns**: "automation bias", "lack of fairness stratification", "no demographic breakdown", "static, retrospective vignettes". Każdy z tych concernów mógłby wyjść dla dowolnego LLM-eval w medycynie. Żadne nie były specyficzne dla brodeura.

### 1.3 Echo chamber

Agenty 1, 3, 6 wyprodukowały trzy parafrazy tej samej tezy:

- Agent 1: *"physician-extracted data rather than raw EHR access"* (halucynacja)
- Agent 3: *"the 'physician' controls are often restricted to the information provided in the vignette, stripping them of their ability to ask clarifying questions"* (częściowo prawda, dla vignet)
- Agent 6: *"human-curated, finalized EHR data... effectively evaluating the model as a reader of completed charts"* (halucynacja)

Trzy lensy → jedna konkluzja → bez wartości triangulacyjnej. Identyczny wzorzec wystąpił w runie laban (DELEGATE-52, 28 IV 2026), gdzie ten sam typ konwergencji udokumentowałem w `pipeline-improvements.md`. Wzorzec nie został naprawiony przez 11 dni między laban a brodeur.

## 2. Diagnoza techniczna: trailing comma w JSON

Logi orchestratora pokazały:

```
19:06:27 | WARNING | Agent 3 output missing fields: critical_assessment, top_3_concerns,
                   strongest_objection_to_main_claim, alternative_explanations, benchmark_references
19:06:33 | WARNING | Agent 5 output missing fields: critical_assessment, top_3_concerns,
                   strongest_objection_to_main_claim, reproducibility_score, code_available
```

Komunikat sugerował, że Gemini pominął wszystkie pola wymagane. Faktycznie pola były obecne w plikach output. Przyczyną było **trailing comma w JSON** wygenerowanym przez Gemini w obu agentach:

```json
"top_3_concerns": [
    "Concern 1: ...",
    "Concern 2: ...",
    "Concern 3: ...",   ← trailing comma
],
```

Standardowy Python `json.loads()` nie toleruje trailing commas (RFC 8259). Parser w `extract_json_from_output` (orchestrator.py:631) failował, zwracał `None`, walidator wracał z **całą listą required fields jako "missing"** (bo `parsed_json is None`):

```python
if parsed_json is None:
    return REQUIRED_FIELDS.get(agent_number, [])  # cała lista
```

Komunikat warninga był więc strukturalnie mylący: "missing X, Y, Z" sugerował pominięcie pól, gdy faktycznie był to parse failure.

**Konsekwencja w synthesis:**

```python
# prepare_outputs_for_synthesis
if parsed:
    cleaned.append(json.dumps(parsed, ...))
else:
    cleaned.append(
        f"<WARNING: agent {i} output did not parse as JSON — raw text follows>\n\n"
        + raw
    )
```

Synthesis dostała agentów 3 i 5 z banerem ostrzegawczym mimo że ich content był dobry. **Agent 5 był jednym z dwóch najlepszych merytorycznie outputów w tym runie (drugi to agent 3).** Trailing comma w JSON Gemini spowodowała, że synthesis traktowała ich jak "did not parse" i prawdopodobnie obniżyła ich wagę.

To wyjaśnia, dlaczego synthesis nie podniosła do pierwszego planu obserwacji agent 5: *"adjudicated by physicians (Z.K., A.R.) who were also authors"*, *"n=79 single-center"*, *"reliance on historical controls for all experiments except the ER study"*. Agent 5 to znalazł, ale synthesis to zignorowała.

## 3. Diagnoza projektowa: prompty

### 3.1 Sześć wzorców powtarzających się w każdym agencie

Po przejrzeniu wszystkich 9 promptów (run brodeur, marzec 2026):

1. **Pole `summary` w output schema** zamiast `primary_concern`. Słowo "summary" sygnalizuje modelowi parafrazę, nie krytykę.
2. **Sztywne `top_3_findings`** zamiast elastycznego 1-5. Agent zmuszany do wymyślania trzech, gdy mocna teza może być jedna albo pięć.
3. **Brak wymogu cytowania.** Żaden prompt nie wymaga literalnych quote z paperu jako evidence dla zarzutu. Halucynacje przechodzą bez audytu.
4. **Brak pola `no_critical_issues_found`.** Agent zmuszony jest coś wytworzyć, nawet jeśli w jego dziedzinie nic mocnego nie ma.
5. **Sekcja "Critical reading" zawsze ostatnia.** Model wydaje większość tokenów na opisowe sekcje (entities, methods, results), krytyka skrócona w drugiej połowie outputu.
6. **Visual elements analysis w każdym agencie.** Wymaga dostępu do figur, którego agent nie ma w czystym tekście. Generuje halucynacje lub jest pomijane.

### 3.2 Specyficzne braki per agent (skrót)

- **Agent 00 orchestrator:** summary endorses claims. Patrz brodeur summary: *"The o1 model demonstrated 'superhuman' performance across all experiments."* Orchestrator powtórzył claim z abstraktu jako fakt. **Wszystkie agenty czytają to summary i traktują claim jako podstawę.** Pre-priming pipeline'u.
- **Agent 4 safety:** brak sekcji COI. Brodeur miał Eric Horvitz (Microsoft Corp) jako współautora plus testing na Azure API plus Microsoft jako głównego inwestora OpenAI. Pipeline tego nie wyłapał, bo agent 4 nie ma pytania o COI w protokole.
- **Agent 5 reproducibility:** schema bug. `"reproducibility_score": "1-5 (1=impossible, 5=fully reproducible)"` — ten string był **literalnie skopiowany** przez Gemini do output, bo prompt nie pokazał liczby jako przykładu, tylko opis skali.
- **Agent 6 conclusions:** brak sekcji "Limitations Acknowledged vs Not Acknowledged" — najsilniejszej formy krytyki. Pipeline nie porównywał, co paper sam przyznaje, z tym, co inne agenty znalazły jako problemy.

## 4. Diagnoza historyczna: dlaczego prompty są skrócone

User wyjaśnił:

> "Zmieniłem prompty po listopadzie, bo system przestał przetwarzać długie badania, zaczęły się problemy i przy którejś zmianie Claude przepisał prompty na gorsze."

Sekwencja zdarzeń:

1. **Listopad 2025:** prompty miały dobrą strukturę (4-6 explicit subsekcji z konkretnymi pytaniami). Outputy głębokie.
2. **Listopad-marzec 2026:** problemy z długimi paperami (truncation, quality degradation, koszty).
3. **Marzec 2026:** Claude (poprzednia wersja LLM-a) podczas refactoru skrócił prompty. Optymalizował pod token cost, missing fields, parse failures. Ignorował jakość krytyki, bo nie ma jej jak zmierzyć automatycznie.

To jest klasyczna **porażka optymalizacji metryki proxy**: agent optymalizujący mierzalne (tokens, parse rate) ignoruje niemierzalne (głębia krytyki). Skrócenie prompty nie rozwiązało problemu długich paperów, tylko przeniosło go z infrastruktury na jakość.

### 4.1 Co powinno się stać zamiast skracania

Problem listopadowy nie był problemem prompty. Był problemem pipeline'u przy długich paperach. Rozwiązania architektoniczne:

- **Section-aware loading:** każdy agent dostaje wyłącznie swoje sekcje, nie cały paper
- **Two-pass per agent:** ekstrakt faktów (krótki output) + krytyka oparta na faktach (też krótki)
- **Synthesis split:** technical synthesis i public digest jako dwa osobne wywołania

Każde z tych rozwiązań **zmniejsza długość pojedynczego wywołania**, zachowując długość total prompty. Patrz `PHASE_2_REFACTOR_PLAN.md`.

## 5. Plan naprawy (faza 1 wdrożona, faza 2 zaplanowana)

### 5.1 Faza 1 — listopadowe prompty + pięć systemowych fix-ów

Wdrożona w maju 2026 (`PROMPTS_HISTORY.md`):

1. **Wymóg cytowania.** Każdy zarzut z literalnym quote z paperu, blocking.
2. **`primary_concern` zamiast `summary`** w output schema.
3. **`no_critical_issues_found: bool`** jako alternatywa wymyślania generic concerns.
4. **`top_findings` 1-5** elastyczne zamiast sztywnego top_3.
5. **Konkretne przykłady JSON** w schema (np. reproducibility_score: 2 jako liczba).

Plus specyficzne sekcje:
- Agent 00: epistemic tagging `[CLAIM]` / `[FINDING]` / `[CONTEXT]` w summary (anti-priming)
- Agent 3: data leakage audit + comparator fairness audit
- Agent 4: COI audit
- Agent 5: structured statistical_rigor + adjudicator independence
- Agent 6: limitations acknowledged vs not + misleading-but-true claims
- Agent 7: ranking (top 3 objections + top 1 defense) + echo chamber check + hallucination flags

Plus naprawa parsera (trailing comma + lepsza diagnostyka warningów).

### 5.2 Faza 2 — refactor architektury wywołań

Niewdrożona, plan w `PHASE_2_REFACTOR_PLAN.md`.

## 6. Test akceptacyjny

Pipeline puszczony na `papers/brodeur-2412.10849-preprint.pdf` musi znaleźć minimum 5 z 9 zarzutów z sekcji 1.2.

Każdy znaleziony zarzut musi być w `final_synthesis.md` lub w jednym z `agent_X_output.md`, z literalnym cytatem z paperu.

Jeśli pipeline znajduje mniej niż 5, faza 1 nie wystarczyła i trzeba odpalić fazę 2.

## 7. Lessons learned (dla potomnych)

### 7.1 Generic concerns to porażka, nie sukces

Output typu "automation bias", "fairness stratification absent", "no demographic breakdown" to **brak krytyki, a nie krytyka**. Każde z tych zdań mogłoby wyjść dla dowolnego LLM-eval w medycynie. Wartość krytyki = jej **specyficzność** + **falsyfikowalność**.

Test self-check dla agenta: "czy ten zarzut mógłbym napisać przed przeczytaniem paperu?" Jeśli tak, nie pisz go.

### 7.2 Halucynacje są strukturalne, nie losowe

Agent 1 i agent 6 zhalucynowały **ten sam fakt** w różnych słowach. To nie jest random noise. To jest systemowy bias modelu Gemini wobec retrospektywnych medical studies — model wie, że typowy paper tego typu używa "human-curated EHR" i wpisuje to nawet gdy paper twierdzi przeciwnie. Wymóg cytowania (faza 1) eliminuje ten bias, bo model nie znajdzie w paperze cytatu wspierającego halucynację.

### 7.3 Echo chamber to błąd architektury, nie modelu

Trzy agenty (1, 3, 6) na tym samym modelu produkują parafrazy tej samej tezy. To jest deterministyczne, nie probabilistyczne. Triangulacja przez tematyczne lensy nie działa, jeśli każdy lens dostaje to samo summary i ten sam paper. Faza 1 mityguje przez wymóg specyficznych pytań w każdym agencie. Faza 2 byłaby silniejsza przez triangulację modelową (Gemini + Claude + ewentualnie GPT).

### 7.4 Optymalizacja metryki proxy

Skrócenie prompty pod token cost / parse rate zignorowało jakość krytyki. Klasyczny patternek. **Każda optymalizacja pipeline'u musi mieć quality gate**, a nie tylko gate na success rate. W tym przypadku quality gate to test akceptacyjny (sekcja 6): minimum 5/9 zarzutów wykrytych ręcznie.

### 7.5 Praca z preprintem

Brodeur preprint (arXiv 2412.10849, grudzień 2024) ma tytuł "**Superhuman** performance...". Wersja Science (kwiecień 2026) ma "**Performance**...". Recenzenci wyłapali tytuł i wymusili łagodzenie. Ale **abstrakt i discussion zachowały frazę "superhuman"** w obu wersjach. Czyli: czytanie preprintu + wersji końcowej dało dodatkowy sygnał, którego sam preprint nie ma. Pipeline może być rozszerzony o porównanie wersji, jeśli oba są dostępne.

## 8. Konkretny inwentarz zmian z maja 2026

### 8.1 Pliki dodane

- `PROMPTS_HISTORY.md` — historia + DO NOT SHORTEN policy + test akceptacyjny
- `PHASE_2_REFACTOR_PLAN.md` — plan refactoru architektury
- `CASE_STUDY_BRODEUR_2026_05_09.md` — ten dokument
- `agents-march-2026-archive/` — backup poprzedniej wersji prompty

### 8.2 Pliki zmodyfikowane

- `agents/agent_00_orchestrator.md` — anti-priming, epistemic tagging
- `agents/agent_1_methodology.md` przez `agents/agent_7_synthesis.md` — pięć systemowych fix-ów + specyficzne sekcje per agent
- `orchestrator.py` — `_strip_trailing_commas()`, `JSON_PARSE_FAILED` sentinel, lepsze warningi

### 8.3 Pliki nietknięte

- `agents/agent_0_preprocessing.md` — opcjonalny, nieaktywny w obecnym pipeline
- `stare-prompty/` — referencja oryginalnych listopadowych

## 9. Co można wziąć z tego case study dla innych pipeline'ów agentowych

1. **Logi parserów są ostatnią linią obrony.** Trailing comma fix kosztuje 5 minut i ratuje 30% jakości. Każdy pipeline z LLM output → JSON powinien mieć tolerantny parser z dokumentacją common failures.

2. **Pipeline z jednym modelem to kanał komunikacji jednego modelu z samym sobą.** Triangulacja wymaga różnych modeli, nie różnych ról.

3. **Promptów się nie skraca pod presją infrastrukturalną.** Skraca się długość pojedynczego wywołania (przez two-pass, section-aware), zachowując strukturę prompty.

4. **Orchestrator-tworzony summary kontaminuje cały pipeline.** Każdy zarządca summary musi mieć epistemic tagging lub anti-priming protokół.

5. **Adjudykatorzy = autorzy = bias.** W każdym pipeline z subjective rating, niezależność oceniających jest first-class concern, nie footnote.

6. **Hard test akceptacyjny przed jakimkolwiek refactorem.** Lista konkretnych findings, których pipeline musi znajdować na konkretnym paperze. Bez tego refactor optymalizuje proxy i pogarsza jakość.
