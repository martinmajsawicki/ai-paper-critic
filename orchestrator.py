#!/usr/bin/env python3
"""
Paper Analysis Orchestrator - Enhanced Version
Makes actual API calls to Claude, OpenAI, Gemini, or OpenRouter.
Runs 7 specialized agents (with intelligent routing) to analyze scientific papers.

Features:
- Agent 0 paper type detection and routing
- Conditional Agent 2 execution (LLM papers only)
- Resume capability for interrupted analyses
- Parallel agent execution (optional)
- Configurable max_tokens
- Progress indication
- Paper content validation
- Retry logic with exponential backoff
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Local imports
from workflow_manager import WorkflowManager
from utils import (
    load_env_file,
    load_config,
    setup_logging,
    validate_paper_content,
    PaperValidationError,
    AnalysisState,
    ProgressTimer,
    format_duration,
    make_api_request,
    retry_with_backoff,
    RetryError,
    logger,
)


# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

def get_model_info() -> Dict[str, Any]:
    """
    Detect which model and provider to use from environment.

    Returns:
        Dictionary with provider, model_id, and api_key

    Raises:
        ValueError: If no API credentials are found
    """
    # Check for OpenRouter first
    if os.environ.get("OPENROUTER_API_KEY") and os.environ.get("OPENROUTER_MODEL"):
        return {
            "provider": "openrouter",
            "model_id": os.environ.get("OPENROUTER_MODEL"),
            "api_key": os.environ.get("OPENROUTER_API_KEY"),
        }

    # Check for Claude/Anthropic
    if os.environ.get("ANTHROPIC_API_KEY"):
        return {
            "provider": "anthropic",
            "model_id": os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            "api_key": os.environ.get("ANTHROPIC_API_KEY"),
        }

    # Check for OpenAI
    if os.environ.get("OPENAI_API_KEY"):
        return {
            "provider": "openai",
            "model_id": os.environ.get("OPENAI_MODEL", "gpt-4-turbo"),
            "api_key": os.environ.get("OPENAI_API_KEY"),
        }

    # Check for Gemini
    if os.environ.get("GOOGLE_API_KEY"):
        return {
            "provider": "gemini",
            "model_id": os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-exp"),
            "api_key": os.environ.get("GOOGLE_API_KEY"),
        }

    raise ValueError(
        "No API credentials found. Set one of:\n"
        "  - OPENROUTER_API_KEY + OPENROUTER_MODEL\n"
        "  - ANTHROPIC_API_KEY + CLAUDE_MODEL\n"
        "  - OPENAI_API_KEY + OPENAI_MODEL\n"
        "  - GOOGLE_API_KEY + GEMINI_MODEL"
    )


def get_friendly_model_name(model_id: str) -> str:
    """Extract friendly model name for folder naming."""
    model_id_lower = model_id.lower()

    if 'claude' in model_id_lower:
        if 'opus' in model_id_lower:
            return "Opus"
        elif 'sonnet' in model_id_lower:
            return "Sonnet"
        elif 'haiku' in model_id_lower:
            return "Haiku"
        return "Claude"
    elif 'gpt' in model_id_lower:
        return "GPT"
    elif 'gemini' in model_id_lower:
        return "Gemini"
    elif 'kimi' in model_id_lower:
        return "Kimi"
    elif 'grok' in model_id_lower:
        return "Grok"
    elif 'qwen' in model_id_lower:
        return "Qwen"
    elif 'minimax' in model_id_lower:
        return "MiniMax"
    elif '/' in model_id_lower:
        # OpenRouter format: provider/model-name
        return model_id_lower.split('/')[-1].split('-')[0].capitalize()

    return model_id.capitalize()


# =============================================================================
# API CALL FUNCTIONS
# =============================================================================

def dump_api_failure(
    error_dump_dir: Optional[Path],
    error_dump_label: Optional[str],
    provider: str,
    model_id: str,
    prompt_size_chars: int,
    failure_kind: str,
    response_data: Optional[Dict[str, Any]] = None,
    error_body: Optional[str] = None,
) -> Optional[Path]:
    """
    Write full API failure diagnostics to disk.

    Captures everything the provider returned — finish_reason, safety_ratings,
    usage, error body — so the user can diagnose without guessing. No-op if
    the dump dir isn't configured (e.g., early bootstrap failures).
    """
    if not error_dump_dir or not error_dump_label:
        return None

    api_errors_dir = error_dump_dir / "api_errors"
    try:
        api_errors_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%H%M%S")
        path = api_errors_dir / f"{error_dump_label}_{timestamp}.json"

        payload = {
            "timestamp": datetime.now().isoformat(),
            "failure_kind": failure_kind,
            "provider": provider,
            "model_id": model_id,
            "prompt_size_chars": prompt_size_chars,
            "response": response_data,
            "error_body": error_body,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False, default=str)
        logger.error(f"API failure diagnostics written to {path}")
        return path
    except Exception as e:
        logger.error(f"Could not write error dump: {e}")
        return None


def call_lm_api(
    prompt: str,
    model_info: Dict[str, Any],
    config: Dict[str, Any],
    temperature: Optional[float] = None,
    error_dump_dir: Optional[Path] = None,
    error_dump_label: Optional[str] = None,
) -> str:
    """
    Make API call to LLM with retry logic.

    Args:
        prompt: The prompt to send
        model_info: Provider, model_id, and api_key
        config: Configuration dictionary
        temperature: Override default temperature
        error_dump_dir: If set, failures write full response to this dir
        error_dump_label: Label used for the dump file (e.g., "agent_2")

    Returns:
        Model response text

    Raises:
        RetryError: If all retry attempts fail
        ValueError: On null content (fast-fail, not retried)
    """
    provider = model_info["provider"]
    model_id = model_info["model_id"]
    api_key = model_info["api_key"]
    temp = temperature if temperature is not None else config.get('temperature', 0.7)

    # Get max_tokens for this provider
    max_tokens_config = config.get('max_tokens', {})
    if isinstance(max_tokens_config, dict):
        max_tokens = max_tokens_config.get(provider, max_tokens_config.get('default', 8192))
    else:
        max_tokens = max_tokens_config

    kwargs = {
        "prompt": prompt,
        "model_id": model_id,
        "api_key": api_key,
        "temperature": temp,
        "max_tokens": max_tokens,
        "config": config,
        "error_dump_dir": error_dump_dir,
        "error_dump_label": error_dump_label,
    }

    if provider == "openrouter":
        return call_openrouter(**kwargs)
    elif provider == "anthropic":
        return call_anthropic(**kwargs)
    elif provider == "openai":
        return call_openai(**kwargs)
    elif provider == "gemini":
        return call_gemini(**kwargs)
    else:
        raise ValueError(f"Unknown provider: {provider}")


def _handle_http_error(
    e: urllib.error.HTTPError,
    provider: str,
    model_id: str,
    prompt_size: int,
    error_dump_dir: Optional[Path],
    error_dump_label: Optional[str],
) -> None:
    """Log an HTTPError, dump its body, then re-raise."""
    try:
        error_body = e.read().decode()
    except Exception:
        error_body = str(e)
    logger.error(f"{provider} HTTP {e.code}: {error_body[:500]}")
    dump_api_failure(
        error_dump_dir, error_dump_label, provider, model_id, prompt_size,
        failure_kind=f"http_{e.code}", error_body=error_body,
    )
    raise


@retry_with_backoff(max_retries=3, base_delay=2.0)
def call_openrouter(
    prompt: str,
    model_id: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    config: Dict[str, Any],
    error_dump_dir: Optional[Path] = None,
    error_dump_label: Optional[str] = None,
) -> str:
    """Call OpenRouter API with retry logic."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    data = {
        "model": model_id,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://paper-analysis-system.local",
        "X-Title": "Paper Analysis System",
    }
    timeout = config.get('timeout', 300)
    req = urllib.request.Request(
        url, data=json.dumps(data).encode(), headers=headers, method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        _handle_http_error(e, "openrouter", model_id, len(prompt),
                           error_dump_dir, error_dump_label)
        return ""  # unreachable

    choice = result.get("choices", [{}])[0]
    content = choice.get("message", {}).get("content")
    if content is None:
        finish_reason = choice.get("finish_reason", "unknown")
        native_finish = choice.get("native_finish_reason")
        dump_api_failure(
            error_dump_dir, error_dump_label, "openrouter", model_id,
            len(prompt), failure_kind="null_content", response_data=result,
        )
        raise ValueError(
            f"OpenRouter returned null content. "
            f"finish_reason={finish_reason}, native={native_finish}. "
            f"See api_errors/ dump for safety_ratings and full response."
        )
    return content


@retry_with_backoff(max_retries=3, base_delay=2.0)
def call_anthropic(
    prompt: str,
    model_id: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    config: Dict[str, Any],
    error_dump_dir: Optional[Path] = None,
    error_dump_label: Optional[str] = None,
) -> str:
    """Call Anthropic API with retry logic."""
    url = "https://api.anthropic.com/v1/messages"
    data = {
        "model": model_id,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    timeout = config.get('timeout', 300)
    req = urllib.request.Request(
        url, data=json.dumps(data).encode(), headers=headers, method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        _handle_http_error(e, "anthropic", model_id, len(prompt),
                           error_dump_dir, error_dump_label)
        return ""  # unreachable

    blocks = result.get("content", [])
    text = blocks[0].get("text") if blocks else None
    if not text:
        stop_reason = result.get("stop_reason", "unknown")
        dump_api_failure(
            error_dump_dir, error_dump_label, "anthropic", model_id,
            len(prompt), failure_kind="empty_content", response_data=result,
        )
        raise ValueError(
            f"Anthropic returned empty content. stop_reason={stop_reason}. "
            f"See api_errors/ dump for full response."
        )
    return text


@retry_with_backoff(max_retries=3, base_delay=2.0)
def call_openai(
    prompt: str,
    model_id: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    config: Dict[str, Any],
    error_dump_dir: Optional[Path] = None,
    error_dump_label: Optional[str] = None,
) -> str:
    """Call OpenAI API with retry logic."""
    url = "https://api.openai.com/v1/chat/completions"
    data = {
        "model": model_id,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    timeout = config.get('timeout', 300)
    req = urllib.request.Request(
        url, data=json.dumps(data).encode(), headers=headers, method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        _handle_http_error(e, "openai", model_id, len(prompt),
                           error_dump_dir, error_dump_label)
        return ""  # unreachable

    choice = result.get("choices", [{}])[0]
    content = choice.get("message", {}).get("content")
    if content is None:
        finish_reason = choice.get("finish_reason", "unknown")
        dump_api_failure(
            error_dump_dir, error_dump_label, "openai", model_id,
            len(prompt), failure_kind="null_content", response_data=result,
        )
        raise ValueError(
            f"OpenAI returned null content. finish_reason={finish_reason}. "
            f"See api_errors/ dump for full response."
        )
    return content


@retry_with_backoff(max_retries=3, base_delay=2.0)
def call_gemini(
    prompt: str,
    model_id: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    config: Dict[str, Any],
    error_dump_dir: Optional[Path] = None,
    error_dump_label: Optional[str] = None,
) -> str:
    """Call Google Gemini API with retry logic."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent"
    data = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }
    timeout = config.get('timeout', 300)
    req = urllib.request.Request(
        f"{url}?key={api_key}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        _handle_http_error(e, "gemini", model_id, len(prompt),
                           error_dump_dir, error_dump_label)
        return ""  # unreachable

    candidates = result.get("candidates") or []
    candidate = candidates[0] if candidates else {}
    parts = candidate.get("content", {}).get("parts") or []
    text = parts[0].get("text") if parts else None
    if not text:
        finish_reason = candidate.get("finishReason", "unknown")
        safety = candidate.get("safetyRatings", [])
        dump_api_failure(
            error_dump_dir, error_dump_label, "gemini", model_id,
            len(prompt), failure_kind="empty_content", response_data=result,
        )
        raise ValueError(
            f"Gemini returned empty content. finishReason={finish_reason}, "
            f"safety_categories_flagged={[s.get('category') for s in safety if s.get('blocked')]}. "
            f"See api_errors/ dump for full response."
        )
    return text


# =============================================================================
# AGENT PROMPT MANAGEMENT
# =============================================================================

def read_file(filepath: Path) -> str:
    """Read file content with encoding handling."""
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def load_agent_prompt(agent_number: int, script_dir: Path) -> str:
    """Load agent prompt from agents directory."""
    agent_files = {
        0: "agent_00_orchestrator.md",
        1: "agent_1_methodology.md",
        2: "agent_2_prompts.md",
        3: "agent_3_benchmarks.md",
        4: "agent_4_safety.md",
        5: "agent_5_reproducibility.md",
        6: "agent_6_conclusions.md",
        7: "agent_7_synthesis.md"
    }

    agent_path = script_dir / "agents" / agent_files[agent_number]
    return read_file(agent_path)


def create_agent_task_prompt(
    agent_number: int,
    paper_content: str,
    script_dir: Path,
    previous_outputs: Optional[List[str]] = None,
    orchestrator_output: Optional[str] = None
) -> str:
    """
    Create complete prompt for agent.

    Args:
        agent_number: Agent number (0-7)
        paper_content: Full paper text
        script_dir: Script directory for loading prompts
        previous_outputs: List of outputs from agents 1-6 (for agent 7)
        orchestrator_output: Output from agent 0 (for agents 1-6)

    Returns:
        Complete prompt string
    """
    agent_prompt = load_agent_prompt(agent_number, script_dir)

    if agent_number == 0:
        # Agent 0 (Orchestrator) receives only the paper
        prompt = f"{agent_prompt}\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "PAPER TO ANALYZE\n"
        prompt += "=" * 80 + "\n\n"
        prompt += paper_content
        return prompt

    elif agent_number == 7:
        # Agent 7 receives paper + all previous outputs
        prompt = f"{agent_prompt}\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "PAPER CONTENT\n"
        prompt += "=" * 80 + "\n\n"
        prompt += paper_content + "\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "AGENT OUTPUTS (1-6)\n"
        prompt += "=" * 80 + "\n\n"

        for i, output in enumerate(previous_outputs or [], 1):
            prompt += f"\n### AGENT {i} OUTPUT:\n\n"
            prompt += output + "\n\n"

        return prompt

    else:
        # Agents 1-6 receive paper + orchestrator context (if available)
        prompt = f"{agent_prompt}\n\n"

        if orchestrator_output:
            prompt += "=" * 80 + "\n"
            prompt += "ORCHESTRATOR CONTEXT\n"
            prompt += "=" * 80 + "\n\n"
            prompt += orchestrator_output + "\n\n"

        prompt += "=" * 80 + "\n"
        prompt += "PAPER TO ANALYZE\n"
        prompt += "=" * 80 + "\n\n"
        prompt += paper_content
        return prompt


def save_output(results_dir: Path, agent_number: int, content: str) -> Path:
    """Save agent output to results directory."""
    results_dir.mkdir(parents=True, exist_ok=True)

    if agent_number == 7:
        filename = "final_synthesis.md"
    elif agent_number == 0:
        filename = "agent_00_orchestrator.md"
    else:
        filename = f"agent_{agent_number}_output.md"

    output_path = results_dir / filename

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content or "")

    return output_path


# =============================================================================
# AGENT OUTPUT POSTPROCESSING
# =============================================================================

# Required JSON fields per agent (for validation).
# Updated 2026-05 to match the agent prompt schema in agents/agent_*.md.
# If you change a prompt's output schema, update this list to match.
REQUIRED_FIELDS: Dict[int, List[str]] = {
    1: ["primary_concern", "top_findings", "critical_issues",
        "no_critical_issues_found"],
    2: ["primary_concern", "top_findings", "critical_issues",
        "instruction_references", "no_critical_issues_found",
        "prompt_sensitivity_brief"],
    3: ["primary_concern", "top_findings", "critical_issues",
        "alternative_explanations", "data_leakage_assessment",
        "comparator_fairness_assessment", "benchmark_references",
        "no_critical_issues_found"],
    4: ["primary_concern", "top_findings", "critical_issues",
        "coi_assessment", "risk_level", "deployment_ready",
        "no_critical_issues_found"],
    5: ["primary_concern", "top_findings", "critical_issues",
        "reproducibility_score", "code_available", "data_available",
        "statistical_rigor_assessment", "adjudicator_independence_assessment",
        "no_critical_issues_found"],
    6: ["primary_concern", "stated_contributions", "claim_evidence_mapping",
        "overclaims_detected", "misleading_but_true_claims",
        "limitations_acknowledged", "limitations_not_acknowledged",
        "no_critical_issues_found", "evidence_quality"],
}


JSON_PARSE_FAILED = "<JSON_PARSE_FAILED>"


def _strip_trailing_commas(s: str) -> str:
    """Remove trailing commas before closing braces/brackets.

    Gemini and other LLMs often emit `[..., ,]` or `{..., }` which is invalid
    per RFC 8259. This makes the parser tolerant of that single common error.
    Run brodeur 2026-05-09 lost agent_3 and agent_5 outputs to this exact bug.
    """
    return re.sub(r',(\s*[}\]])', r'\1', s)


def extract_json_from_output(raw_output: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON object from agent output that may contain markdown wrapping.

    Handles common patterns:
    - Pure JSON
    - JSON wrapped in ```json ... ``` code fences
    - JSON embedded in markdown commentary
    - Trailing commas (RFC 8259 violation, common in Gemini output)

    Returns:
        Parsed JSON dict, or None if no valid JSON found
    """
    if not raw_output:
        return None

    # Try 1: Extract from markdown code fence
    fence_match = re.search(r'```(?:json)?\s*\n(\{[\s\S]*?\})\s*\n```', raw_output)
    if fence_match:
        try:
            return json.loads(_strip_trailing_commas(fence_match.group(1)))
        except json.JSONDecodeError:
            pass

    # Try 2: Find the largest JSON object in the output
    json_match = re.search(r'(\{[\s\S]*\})', raw_output)
    if json_match:
        try:
            return json.loads(_strip_trailing_commas(json_match.group(1)))
        except json.JSONDecodeError:
            pass

    return None


def validate_agent_output(
    agent_number: int,
    parsed_json: Optional[Dict[str, Any]]
) -> List[str]:
    """
    Validate that agent output contains required fields.

    Returns:
        List of missing field names. Sentinel [JSON_PARSE_FAILED] when the
        parser could not extract any JSON (distinct from "fields missing").
    """
    if parsed_json is None:
        return [JSON_PARSE_FAILED]

    required = REQUIRED_FIELDS.get(agent_number, [])
    return [f for f in required if f not in parsed_json]


def postprocess_agent_output(
    agent_number: int,
    raw_output: str
) -> Tuple[str, Optional[Dict[str, Any]], List[str]]:
    """
    Postprocess agent output: extract JSON, validate fields, return clean data.

    Returns:
        Tuple of (raw_output, parsed_json_or_None, missing_fields)
    """
    parsed = extract_json_from_output(raw_output)
    missing = validate_agent_output(agent_number, parsed)

    if missing == [JSON_PARSE_FAILED]:
        logger.warning(
            f"Agent {agent_number}: JSON parse failed (likely trailing comma "
            f"or syntax error in model output). Required fields cannot be "
            f"validated. Raw text will be passed to synthesis with warning banner."
        )
    elif missing:
        logger.warning(
            f"Agent {agent_number} output missing required fields: "
            f"{', '.join(missing)}"
        )

    return raw_output, parsed, missing


def prepare_outputs_for_synthesis(
    agent_outputs: Dict[int, str]
) -> List[str]:
    """
    Prepare agent 1-6 outputs for Agent 7 by extracting clean JSON
    where possible, while preserving the full output as fallback.

    Missing required fields are filled with an explicit "<MISSING: ...>" marker
    so Agent 7 can see what's absent rather than silently working around it.

    Returns:
        Ordered list of cleaned outputs for agents 1-6
    """
    cleaned = []
    for i in range(1, 7):
        raw = agent_outputs.get(i, "[Agent skipped]")
        # Pass through skip markers and failure markers unchanged
        if raw.startswith("[Agent") and (
            "skipped" in raw or "FAILED" in raw
        ):
            cleaned.append(raw)
            continue

        parsed = extract_json_from_output(raw)
        if parsed:
            # Mark missing required fields explicitly so Agent 7 sees the gap
            for field in REQUIRED_FIELDS.get(i, []):
                if field not in parsed:
                    parsed[field] = f"<MISSING: agent {i} did not produce '{field}'>"
            cleaned.append(json.dumps(parsed, indent=2, ensure_ascii=False))
        else:
            # Fallback: send raw output with a visible warning banner
            cleaned.append(
                f"<WARNING: agent {i} output did not parse as JSON — raw text follows>\n\n"
                + raw
            )

    return cleaned


# =============================================================================
# PAPER TYPE DETECTION AND ROUTING
# =============================================================================

def parse_orchestrator_output(output: str) -> Dict[str, Any]:
    """
    Parse Agent 0 output to extract routing decisions.

    Args:
        output: Raw output from Agent 0

    Returns:
        Dictionary with paper_type and routing_decisions
    """
    result = {
        'paper_type': 'OTHER',
        'routing_decisions': {
            'agent_1': True,
            'agent_2': True,  # Default to running
            'agent_3': True,
            'agent_4': True,
            'agent_5': True,
            'agent_6': True,
        },
        'confidence': 'low'
    }

    # Use the robust extractor (handles markdown code fences) instead of a
    # fragile greedy regex that often over/under-matches.
    parsed = extract_json_from_output(output)
    if parsed is not None:
        if 'paper_type' in parsed:
            result['paper_type'] = parsed['paper_type']

        if 'orchestration_metadata' in parsed:
            meta = parsed['orchestration_metadata']
            result['paper_type'] = meta.get('paper_type', result['paper_type'])
            result['confidence'] = meta.get('type_confidence', 'low')

            routing = meta.get('routing_decisions', {})
            if 'agent_2_prompts' in routing:
                decision = str(routing['agent_2_prompts']).upper()
                result['routing_decisions']['agent_2'] = decision in ['ALWAYS', 'ONLY_IF']
    else:
        logger.warning(
            "Could not extract JSON from Agent 0 output; falling back to "
            "keyword detection for paper type."
        )

    # Fallback: look for paper type keywords in output
    output_upper = output.upper()
    if 'LLM_EVAL' in output_upper:
        result['paper_type'] = 'LLM_EVAL'
        result['routing_decisions']['agent_2'] = True
    elif 'COMPUTER_VISION' in output_upper or 'CV' in output_upper:
        result['paper_type'] = 'COMPUTER_VISION'
        result['routing_decisions']['agent_2'] = False
    elif 'SYSTEMS' in output_upper:
        result['paper_type'] = 'SYSTEMS'
        result['routing_decisions']['agent_2'] = False
    elif 'THEORY' in output_upper:
        result['paper_type'] = 'THEORY'
        result['routing_decisions']['agent_2'] = False

    return result


def should_run_agent(
    agent_number: int,
    routing_decisions: Dict[str, bool],
    config: Dict[str, Any]
) -> bool:
    """
    Determine if an agent should run based on routing decisions.

    Args:
        agent_number: Agent number (1-6)
        routing_decisions: Routing decisions from Agent 0
        config: Configuration dictionary

    Returns:
        True if agent should run
    """
    # Agent 2 is conditional
    if agent_number == 2:
        if not config.get('agents', {}).get('conditional_agent_2', True):
            return True  # Always run if conditional routing disabled
        return routing_decisions.get('agent_2', True)

    # All other agents always run
    return True


# =============================================================================
# AGENT EXECUTION
# =============================================================================

def run_single_agent(
    agent_number: int,
    paper_content: str,
    model_info: Dict[str, Any],
    config: Dict[str, Any],
    script_dir: Path,
    results_dir: Path,
    orchestrator_output: Optional[str] = None
) -> Tuple[int, str, float]:
    """
    Run a single agent and return its output.

    Args:
        agent_number: Agent number (1-6)
        paper_content: Full paper text
        model_info: API configuration
        config: Configuration dictionary
        script_dir: Script directory
        results_dir: Results directory
        orchestrator_output: Output from Agent 0

    Returns:
        Tuple of (agent_number, output, duration)
    """
    agent_names = {
        1: "Methodology and Representation",
        2: "Prompt and Instruction Architecture",
        3: "Benchmark and Task-Ecology",
        4: "Safety, Bias, and Threat Model",
        5: "Reproducibility and Evidence Quality",
        6: "Conclusions, Claims, Interpretive Scope"
    }

    start_time = time.time()
    logger.info(f"Agent {agent_number}: {agent_names.get(agent_number, 'Unknown')}")

    prompt = create_agent_task_prompt(
        agent_number,
        paper_content,
        script_dir,
        orchestrator_output=orchestrator_output
    )

    output = call_lm_api(
        prompt, model_info, config,
        error_dump_dir=results_dir,
        error_dump_label=f"agent_{agent_number}",
    )
    duration = time.time() - start_time

    # Postprocess: extract JSON, validate required fields
    raw_output, parsed_json, missing_fields = postprocess_agent_output(
        agent_number, output
    )
    if missing_fields == [JSON_PARSE_FAILED]:
        logger.warning(
            f"Agent {agent_number}: JSON parse failed; raw text flagged "
            f"with warning banner for synthesis."
        )
    elif missing_fields:
        logger.warning(
            f"Agent {agent_number} missing required fields: "
            f"{', '.join(missing_fields)} (flagging for synthesis)"
        )

    save_output(results_dir, agent_number, output)
    logger.info(f"Agent {agent_number} complete ({format_duration(duration)})")

    return agent_number, output, duration


def _failure_marker(agent_num: int, exc: Exception) -> str:
    """Produce a marker string that Agent 7 can tell apart from real output."""
    reason = str(exc).splitlines()[0][:200] if str(exc) else type(exc).__name__
    return f"[Agent {agent_num} FAILED: {reason}]"


def run_agents_sequential(
    agents_to_run: List[int],
    paper_content: str,
    model_info: Dict[str, Any],
    config: Dict[str, Any],
    script_dir: Path,
    results_dir: Path,
    state: AnalysisState,
    orchestrator_output: Optional[str] = None
) -> Dict[int, str]:
    """Run agents sequentially, tolerating per-agent failures."""
    outputs: Dict[int, str] = {}

    for agent_num in agents_to_run:
        try:
            _, output, duration = run_single_agent(
                agent_num,
                paper_content,
                model_info,
                config,
                script_dir,
                results_dir,
                orchestrator_output
            )
            outputs[agent_num] = output
            state.mark_agent_complete(
                agent_num,
                f"agent_{agent_num}_output.md",
                duration
            )

        except Exception as e:
            logger.error(
                f"Agent {agent_num} failed after retries: {e}. "
                f"Continuing pipeline with remaining agents."
            )
            outputs[agent_num] = _failure_marker(agent_num, e)
            state.mark_agent_failed(agent_num, str(e))

    return outputs


def run_agents_parallel(
    agents_to_run: List[int],
    paper_content: str,
    model_info: Dict[str, Any],
    config: Dict[str, Any],
    script_dir: Path,
    results_dir: Path,
    state: AnalysisState,
    orchestrator_output: Optional[str] = None
) -> Dict[int, str]:
    """Run agents in parallel, tolerating per-agent failures."""
    outputs: Dict[int, str] = {}
    max_workers = config.get('agents', {}).get('parallel_workers', 3)

    logger.info(f"Running {len(agents_to_run)} agents in parallel (workers: {max_workers})")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                run_single_agent,
                agent_num,
                paper_content,
                model_info,
                config,
                script_dir,
                results_dir,
                orchestrator_output
            ): agent_num
            for agent_num in agents_to_run
        }

        for future in as_completed(futures):
            agent_num = futures[future]
            try:
                _, output, duration = future.result()
                outputs[agent_num] = output
                state.mark_agent_complete(
                    agent_num,
                    f"agent_{agent_num}_output.md",
                    duration
                )
            except Exception as e:
                logger.error(
                    f"Agent {agent_num} failed after retries: {e}. "
                    f"Continuing pipeline with remaining agents."
                )
                outputs[agent_num] = _failure_marker(agent_num, e)
                state.mark_agent_failed(agent_num, str(e))

    return outputs


# =============================================================================
# MAIN ORCHESTRATION
# =============================================================================

def main(
    paper_path: str,
    resume: bool = False,
    parallel: bool = False,
    config_path: Optional[str] = None
) -> int:
    """
    Main orchestration function.

    Args:
        paper_path: Path to paper file
        resume: Whether to resume interrupted analysis
        parallel: Whether to run agents in parallel
        config_path: Optional path to config file

    Returns:
        Exit code (0 = success)
    """
    # Load configuration
    load_env_file()
    config = load_config(config_path)

    # Override parallel setting if specified
    if parallel:
        config.setdefault('agents', {})['run_parallel'] = True

    logger.info("=" * 70)
    logger.info("PAPER ANALYSIS ORCHESTRATOR")
    logger.info("=" * 70)

    # Get model info
    try:
        model_info = get_model_info()
        friendly_name = get_friendly_model_name(model_info['model_id'])
    except ValueError as e:
        logger.error(str(e))
        return 1

    # Initialize WorkflowManager
    try:
        wm = WorkflowManager(paper_path, model_name=friendly_name)
    except FileNotFoundError as e:
        logger.error(f"Error initializing workflow: {e}")
        return 1

    script_dir = Path(__file__).parent

    # Initialize state for resume capability
    state = AnalysisState(wm.results_dir)

    # Check for resume
    if resume and state.can_resume():
        resume_info = state.get_resume_info()
        logger.info(f"Resuming analysis from Agent {resume_info['next_agent']}")
        completed_agents = resume_info['completed_agents']
    else:
        state.start_analysis(paper_path, model_info['model_id'])
        completed_agents = []

    # Read and validate paper
    logger.info(f"Reading paper: {paper_path}")
    try:
        paper_content = wm.read_paper()
        paper_chars = len(paper_content)
        logger.info(f"Paper loaded ({paper_chars:,} characters)")

        # Size warning — papers above ~400K chars risk prompt overflow on
        # 200K-token-context models (most Claude/GPT variants). Gemini 2.5
        # Pro/Flash (1M context) handles this range comfortably.
        size_warn_threshold = config.get('validation', {}).get(
            'size_warn_chars', 400000
        )
        if paper_chars > size_warn_threshold:
            logger.warning(
                f"Paper is large ({paper_chars:,} chars). Context overflow "
                f"likely on 200K-token models. Consider a 1M-context model "
                f"(e.g., Gemini 2.5 Pro/Flash) or splitting the paper."
            )

        # Validate paper content
        validation_config = config.get('validation', {})
        validation = validate_paper_content(
            paper_content,
            min_length=validation_config.get('min_paper_length', 1000),
            min_words=validation_config.get('min_paper_words', 200),
            max_garbage_ratio=validation_config.get('max_garbage_ratio', 0.3)
        )

        if validation['warnings']:
            for warning in validation['warnings']:
                logger.warning(warning)

    except PaperValidationError as e:
        logger.error(f"Paper validation failed: {e}")
        return 1
    except Exception as e:
        logger.error(f"Error reading paper: {e}")
        return 1

    # Display analysis info
    logger.info(f"Paper ID: {wm.paper_id}")
    logger.info(f"Model: {model_info['model_id']}")
    logger.info(f"Provider: {model_info['provider'].upper()}")
    logger.info(f"Results: results/{wm.paper_id}/")

    agent_outputs: Dict[int, str] = {}
    orchestrator_output: Optional[str] = None
    routing_decisions: Dict[str, bool] = {}

    # ==========================================================================
    # PHASE 1: Run Agent 0 (Orchestrator) for paper type detection
    # ==========================================================================
    if 0 not in completed_agents:
        logger.info("=" * 70)
        logger.info("PHASE 1: PAPER TYPE DETECTION (Agent 0)")
        logger.info("=" * 70)

        try:
            with ProgressTimer("Agent 0 - Orchestrator"):
                prompt = create_agent_task_prompt(0, paper_content, script_dir)
                orchestrator_output = call_lm_api(
                    prompt, model_info, config,
                    error_dump_dir=wm.results_dir,
                    error_dump_label="agent_0",
                )
                save_output(wm.results_dir, 0, orchestrator_output)

            # Parse routing decisions
            parsed = parse_orchestrator_output(orchestrator_output)
            routing_decisions = parsed['routing_decisions']
            paper_type = parsed['paper_type']

            state.set_paper_type(paper_type, routing_decisions)
            logger.info(f"Paper type detected: {paper_type}")
            logger.info(f"Agent 2 (Prompts): {'WILL RUN' if routing_decisions.get('agent_2') else 'SKIPPED'}")

        except Exception as e:
            logger.error(f"Agent 0 failed: {e}")
            state.mark_failed(str(e))
            return 1
    else:
        # Load routing from state
        routing_decisions = state.state.get('routing_decisions', {})
        orchestrator_output = None  # Will be loaded from file if needed

    # ==========================================================================
    # PHASE 2: Run Agents 1-6 (Analysis)
    # ==========================================================================
    logger.info("=" * 70)
    logger.info("PHASE 2: MULTI-LENS ANALYSIS (Agents 1-6)")
    logger.info("=" * 70)

    # Determine which agents to run
    agents_to_run = []
    for agent_num in range(1, 7):
        if agent_num in completed_agents:
            # Load existing output for agent 7
            output_file = wm.results_dir / f"agent_{agent_num}_output.md"
            if output_file.exists():
                agent_outputs[agent_num] = read_file(output_file)
            continue

        if should_run_agent(agent_num, routing_decisions, config):
            agents_to_run.append(agent_num)
        else:
            logger.info(f"Skipping Agent {agent_num} (routing decision)")

    if agents_to_run:
        try:
            run_parallel = config.get('agents', {}).get('run_parallel', False)

            if run_parallel:
                new_outputs = run_agents_parallel(
                    agents_to_run, paper_content, model_info, config,
                    script_dir, wm.results_dir, state, orchestrator_output
                )
            else:
                new_outputs = run_agents_sequential(
                    agents_to_run, paper_content, model_info, config,
                    script_dir, wm.results_dir, state, orchestrator_output
                )

            agent_outputs.update(new_outputs)

        except Exception as e:
            logger.error(f"Analysis phase failed: {e}")
            return 1

    # ==========================================================================
    # PHASE 3: Run Agent 7 (Synthesis)
    # ==========================================================================
    if 7 not in completed_agents:
        logger.info("=" * 70)
        logger.info("PHASE 3: SYNTHESIS (Agent 7)")
        logger.info("=" * 70)

        try:
            # Prepare clean outputs for Agent 7 (JSON extracted, markdown stripped)
            ordered_outputs = prepare_outputs_for_synthesis(agent_outputs)

            # Use higher token limit for Agent 7 to avoid digest truncation
            agent7_config = dict(config)
            agent7_max = config.get('max_tokens', {}).get('agent_7', 16384)
            agent7_config['max_tokens'] = agent7_max

            with ProgressTimer("Agent 7 - Synthesis"):
                prompt = create_agent_task_prompt(
                    7, paper_content, script_dir,
                    previous_outputs=ordered_outputs
                )
                synthesis = call_lm_api(
                    prompt, model_info, agent7_config,
                    error_dump_dir=wm.results_dir,
                    error_dump_label="agent_7",
                )
                save_output(wm.results_dir, 7, synthesis)

            # Validate Polish digest presence via the JSON structure, not a
            # substring match (the English version can contain the word
            # "Polish" and produce a false pass).
            synthesis_json = extract_json_from_output(synthesis)
            polish_ok = False
            if synthesis_json:
                polish = (
                    synthesis_json.get("public_digest", {}).get("polish_version")
                )
                if isinstance(polish, dict):
                    polish_text = " ".join(str(v) for v in polish.values() if v)
                    polish_ok = len(polish_text) > 500
                elif isinstance(polish, str):
                    polish_ok = len(polish) > 500

            if not polish_ok:
                logger.warning(
                    "Polish digest missing or suspiciously short. Consider "
                    "re-running Agent 7 with higher max_tokens."
                )

            state.mark_agent_complete(7, "final_synthesis.md", 0)

        except Exception as e:
            logger.error(f"Synthesis failed: {e}")
            state.mark_failed(str(e))
            return 1

    # ==========================================================================
    # COMPLETE
    # ==========================================================================
    state.mark_complete()
    state.cleanup()

    logger.info("=" * 70)
    logger.info("ANALYSIS COMPLETE")
    logger.info("=" * 70)
    logger.info(f"Results saved in: results/{wm.paper_id}/")
    logger.info(f"  Paper: {wm.paper_id}")
    logger.info(f"  Model: {model_info['model_id']}")
    logger.info(f"  Provider: {model_info['provider'].upper()}")
    logger.info("")
    logger.info("Output files:")
    logger.info("  - final_synthesis.md  <- START HERE")
    logger.info("  - agent_00_orchestrator.md (paper type detection)")
    logger.info("  - agent_1_output.md through agent_6_output.md")

    failed_agents = state.state.get('failed_agents', [])
    if failed_agents:
        logger.warning(
            f"Pipeline completed with {len(failed_agents)} failed agent(s): "
            f"{[a['agent'] for a in failed_agents]}. "
            f"See results/{wm.paper_id}/api_errors/ for diagnostics."
        )
        return 2  # partial success

    return 0


# =============================================================================
# CLI ENTRY POINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze scientific papers using 7 specialized AI agents.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python orchestrator.py papers/my_paper.pdf
  python orchestrator.py papers/my_paper.pdf --parallel
  python orchestrator.py papers/my_paper.pdf --resume
  python orchestrator.py papers/my_paper.pdf --config custom_config.yaml

Environment variables (set one of these):
  OPENROUTER_API_KEY + OPENROUTER_MODEL
  ANTHROPIC_API_KEY + CLAUDE_MODEL
  OPENAI_API_KEY + OPENAI_MODEL
  GOOGLE_API_KEY + GEMINI_MODEL
        """
    )

    parser.add_argument(
        "paper_path",
        help="Path to the paper file (PDF or text)"
    )

    parser.add_argument(
        "--resume", "-r",
        action="store_true",
        help="Resume interrupted analysis from last checkpoint"
    )

    parser.add_argument(
        "--parallel", "-p",
        action="store_true",
        help="Run agents 1-6 in parallel (faster, uses more API quota)"
    )

    parser.add_argument(
        "--config", "-c",
        dest="config_path",
        help="Path to configuration file (YAML or JSON)"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.verbose:
        logger.setLevel("DEBUG")

    try:
        sys.exit(main(
            args.paper_path,
            resume=args.resume,
            parallel=args.parallel,
            config_path=args.config_path
        ))
    except KeyboardInterrupt:
        logger.info("\nAnalysis cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
