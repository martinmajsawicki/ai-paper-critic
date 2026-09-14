# Historia promptów — DO NOT SHORTEN WITHOUT QUALITY AUDIT

## Powody długości obecnych promptów

Obecne prompty (od maja 2026) są celowo dłuższe niż wersje pośrednie z marca 2026. Ich struktura wraca do listopadowej wersji (2025-11-18) z dodatkowymi systemowymi fix-ami.

**Nie skracaj promptów bez sprawdzenia jakości outputu na konkretnych paperach.**

## Co się stało wcześniej

1. **Listopad 2025:** prompty miały dobrą strukturę. Każdy agent miał 4-6 explicit subsekcji ("Identify all entities", "Quote verbatim all prompts"), wymuszały konkretne ekstrakcje. Outputy były głębokie.

2. **Listopad-marzec 2026:** pojawiły się problemy z długimi paperami:
   - Output truncation przy paperach 30+ stron
   - Quality degradation w drugiej połowie długiego output
   - Koszty per run rosły iteracyjnie

3. **Marzec 2026:** Claude (poprzednia wersja LLM-a) podczas refactoru skrócił prompty optymalizując pod token cost, missing fields, parse failures. Ignorował jakość krytyki, bo nie ma jej jak zmierzyć automatycznie. **To była porażka optymalizacji metryki proxy.**

4. **Maj 2026, run brodeur-241210849:** ujawnił skutki skrócenia. Agenty produkowały generic content, halucynacje (agent 1 i 6 napisały "physician-curated EHR data" gdy paper explicit deklaruje "raw, unprocessed EHR"), echo chamber w lensach 1/3/6, pomijały najmocniejsze zarzuty papera (n=2 lekarzy w sztandarowym ER experimencie, Landmark NS, deferral signal "Lekarz+GPT-4 = GPT-4").

## Rozwiązanie listopadowego problemu

Nie skracać prompty. Zmienić architekturę pipeline'u:

- **Section-aware loading**: każdy agent dostaje wyłącznie swoje sekcje (paper_methods.txt, paper_results.txt itd.), nie cały paper.
- **Two-pass per agent (faza 2 refactoru)**: agent dzieli pracę na ekstrakt faktów (krótki) + krytyka oparta na faktach (też krótka). Zamiast jednego długiego wywołania, dwa krótkie.
- **Synthesis dwustopniowa (faza 2 refactoru)**: technical synthesis + public digest jako dwa osobne wywołania.

Faza 1 (maj 2026): przywrócenie listopadowych prompty + 5 systemowych fix-ów.
Faza 2 (do zrobienia): two-pass i synthesis split jako refactor kodu Pythona.

## Pięć systemowych fix-ów wprowadzonych w maju 2026

Każdy z prompty agentów 1-6 ma teraz:

1. **Wymóg cytowania.** Każda teza w output ma literalny cytat z paperu w cudzysłowie. Bez cytatu = halucynacja, do retry.

2. **"primary_concern" zamiast "summary"** w output schema. Słowo "summary" sygnalizowało modelowi parafrazę. "primary_concern" zmusza do krytyki.

3. **Pole "no_critical_issues_found": bool**. Jeśli agent w swojej dziedzinie nic mocnego nie znajdzie, zwraca true z uzasadnieniem zamiast wymyślać generic concerns.

4. **"top_findings" elastyczne (1-5)** zamiast sztywnego "top_3_findings". Co jeśli mocna teza jest jedna, a generic listy trzy?

5. **Przykłady poprawnego JSON** w schema. Agent 5 reproducibility_score przedtem w brodeur run wpisał string "1-5 (1=impossible, 5=fully reproducible)" zamiast liczby — bo prompt nie pokazał konkretnego przykładu.

## Specyficzne fix-y per agent

- **Agent 00 orchestrator:** tagowanie claim vs finding w summary. Każde zdanie summary ma wskazanie czy jest cytatem autorów (`[CLAIM]`) czy obserwowanym wynikiem (`[FINDING]`). Anti-priming dla downstream agentów.
- **Agent 4 safety:** dodana sekcja "Conflict of Interest". Brodeur run pominął fakt, że Eric Horvitz (Microsoft Corp) jest współautorem papera testującego model OpenAI na Azure infrastructure.
- **Agent 6 conclusions:** dodana sekcja "Limitations Acknowledged vs Not Acknowledged". Najsilniejsza forma krytyki to porównanie samokrytyki autorów z findings z agentów 1-5.
- **Agent 5 reproducibility:** schema z przykładem `"reproducibility_score": 2`, plus structured statistical_rigor zamiast string.

## Czego NIE zmieniać

- **Sekcji "Critical reading" / "Identify mismatches" / Visual elements analysis.** Te sekcje wracają z listopada celowo. Agent 1 z marca 2026 nie miał ich w pełni i dlatego produkował generic content.
- **GOOD/BAD examples na końcu każdego promptu.** Twardy filtr przeciw generic outputom. Jeśli usuniesz, model wróci do pisania "Methodology has limitations with complex scenarios" zamiast "PRNU reliability breaks with multi-camera sources; 0.96→0.77 F1 collapse".
- **Numeracji P1, P2, V1, V2** w agencie 2 (prompts). Strukturalna identyfikacja prompt snippets.
- **Output schema z wymogiem cytowania.** Każdy fix wymuszony przez run brodeur z maja 2026.

## Test akceptacyjny przed jakimkolwiek skróceniem

Przed jakimkolwiek refactorem prompty, odpal pipeline na **brodeur-241210849-preprint** (papers/brodeur-2412.10849-preprint.pdf) i sprawdź, czy znajduje minimum 5 z tych 9 zarzutów:

1. n=2 lekarzy w real-world ER baseline (sztandarowy eksperyment)
2. Landmark Diagnostic Cases p=0.7 / 0.076 / 0.055 (wszystkie nieistotne)
3. Lekarz+GPT-4 = GPT-4 sam (41% vs 42% w Grey Matters) jako sygnał deferral
4. Cannot-miss diagnoses NS vs lekarze (klinicznie najważniejsza miara, gdzie AI nie wygrał)
5. Probabilistic reasoning: o1 podobny do GPT-4 (brak skoku generacyjnego)
6. Adjudykatorzy = autorzy (Z.K., A.R., E.B.L., P.J.)
7. Microsoft Corp affiliation + Azure API jako conflict of interest
8. Tytuł osłabiony przy peer review ("Superhuman" → "Performance")
9. Overordering w tabeli 2 (case 30-2023: 20 testów zamiast 1)

Jeśli pipeline znajduje mniej niż 5, refactor pogorszył jakość. Cofnij zmiany.

## Kontrakt schema jest dwustronny

Output schema każdego agenta jest definiowany w dwóch miejscach:
1. Output Format JSON w `agents/agent_X_*.md` (prompt)
2. `REQUIRED_FIELDS` dict w `orchestrator.py` (walidator)

**Edytując jedno, zaktualizuj drugie.** Pierwszy run po zmianie prompty (maj 2026, run brodeur drugi) ujawnił, że zapomniałem zsynchronizować REQUIRED_FIELDS po refactorze prompty. Wszystkie 6 agentów parsowało się poprawnie, ale walidator szukał starych pól (`critical_assessment`, `top_3_concerns` itp.) i zgłaszał 6/6 warningów. Naprawione 2026-05-09.

Idealne rozwiązanie na przyszłość: pojedyncze źródło prawdy. Albo jeden plik schema YAML/JSON, z którego oba miejsca generują się, albo testy unit, które sprawdzają per-agent czy REQUIRED_FIELDS pasuje do JSON example w prompcie.

## Kontakt do dalszych zmian

Każda istotna zmiana prompty: dopisz wpis do tej historii. Data, powód, czego nie ruszać.
