# CLAUDE.md - Paper Analysis System

## Czym jest ten projekt

System do krytycznej analizy artykułów naukowych wykorzystujący 8 wyspecjalizowanych agentów AI. Automatycznie wykrywa typ artykułu, uruchamia odpowiednie analizy (sekwencyjnie lub równolegle) i generuje syntezę techniczną oraz digesty publiczne w języku angielskim i polskim.

## Architektura 8 agentów

```
Paper → Agent 0 (Orchestrator) → Agents 1-6 (parallel) → Agent 7 (Synthesis) → Output
```

| Agent | Rola | Plik |
|-------|------|------|
| 0 | Orchestrator - wykrywa typ paperu, routuje | `agent_00_orchestrator.md` |
| 1 | Methodology & Representation | `agent_1_methodology.md` |
| 2 | Prompts & Instructions (tylko LLM papers) | `agent_2_prompts.md` |
| 3 | Benchmarks & Task-Ecology | `agent_3_benchmarks.md` |
| 4 | Safety, Bias & Threats | `agent_4_safety.md` |
| 5 | Reproducibility & Evidence | `agent_5_reproducibility.md` |
| 6 | Conclusions & Claims | `agent_6_conclusions.md` |
| 7 | Synthesis + digesty PL/EN | `agent_7_synthesis.md` |

## Kluczowe pliki

- `cli.py` - interaktywny interfejs (główny sposób użycia)
- `orchestrator.py` - silnik orkiestracji agentów
- `workflow_manager.py` - zarządzanie plikami i workflow
- `utils.py` - narzędzia współdzielone
- `config.yaml` - konfiguracja (parallel, timeouts, retry)
- `agents/` - system prompts dla każdego agenta

## Szybki start

```bash
source venv/bin/activate
python cli.py
```

Lub z command line:
```bash
python orchestrator.py papers/paper.pdf --parallel
python orchestrator.py papers/paper.pdf --resume  # wznowienie
```

## Wspierane modele

Przez OpenRouter (200+ modeli) lub bezpośrednio:
- Anthropic Claude
- OpenAI GPT-4/5
- Google Gemini
- Grok, Qwen, MiniMax i inne

Klucze API w `.env` (wzór w `.env.example`).

## Typy artykułów (auto-detekcja)

- `LLM_EVAL` - pełna analiza z Agent 2
- `COMPUTER_VISION` - pomija Agent 2
- `TRADITIONAL_ML` - warunkowy Agent 2
- `SYSTEMS`, `THEORY` - uproszczona ścieżka

## Output

```
results/{SanitizedName}_{DDMMYYYY}_{Model}/
├── final_synthesis.md       ← główny wynik
├── agent_00_orchestrator.md
├── agent_1_output.md ... agent_6_output.md
```

Nazwy folderów są sanityzowane (usuwane URL-e, znaki specjalne, obcinane do 50 znaków).

## Pipeline postprocessing

Między odpowiedzią agenta 1-6 a przekazaniem do Agent 7:
1. JSON jest ekstraowany z markdown wrappera (obsługa Gemini/DeepSeek)
2. Wymagane pola są walidowane (risk_level, reproducibility_score, etc.)
3. Brakujące pola są logowane jako warning
4. Agent 7 dostaje czyste JSON-y zamiast mieszanki markdown+JSON

Agent 7 ma osobny limit tokenów (16384 vs 8192) — zapobiega obcinaniu digestu polskiego.

## Konwencje kodu

- Python 3.8+
- PyMuPDF do ekstrakcji tekstu (PDF, EPUB, XPS, MOBI)
- ThreadPoolExecutor dla parallel execution
- Retry z exponential backoff
- Testy w `tests/` (pytest)

## Typowe zadania rozwojowe

1. **Dodanie nowego agenta**: stwórz `agents/agent_X_name.md`, zarejestruj w `orchestrator.py`
2. **Modyfikacja analizy**: edytuj prompt w `agents/agent_N_*.md`
3. **Nowy model**: dodaj w `.env` i `cli.py` (sekcja modeli)
4. **Nowy format pliku**: rozszerz `utils.py` (funkcje ekstrakcji)

## Status

Produkcyjny - aktywnie używany do analizy artykułów AI/ML.
