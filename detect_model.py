#!/usr/bin/env python3
"""
Detect the current Claude model being used.
Works with Claude Code environments.
"""

import os
import json
from pathlib import Path


def detect_model_from_environment():
    """Try to detect model from environment variables."""
    # Check common environment variable patterns
    env_vars = [
        'CLAUDE_MODEL',
        'ANTHROPIC_MODEL',
        'MODEL_NAME',
        'AI_MODEL'
    ]

    for var in env_vars:
        if var in os.environ:
            model = os.environ[var]
            if model:
                return model

    return None


def detect_model_from_claude_code_config():
    """Try to detect model from Claude Code configuration files."""
    possible_paths = [
        Path.home() / '.claude' / 'config.json',
        Path.home() / '.config' / 'claude' / 'config.json',
        Path.home() / '.claude-code' / 'config.json',
    ]

    for config_path in possible_paths:
        try:
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    if 'model' in config:
                        return config['model']
                    if 'default_model' in config:
                        return config['default_model']
        except (json.JSONDecodeError, IOError, KeyError):
            continue

    return None


def extract_model_name_from_full_id(model_id):
    """
    Extract friendly model name from full model ID.

    Examples:
    - claude-haiku-4-5-20251001 -> Haiku
    - claude-sonnet-4-5-20250929 -> Sonnet
    - claude-opus-4-20250514 -> Opus
    """
    if not model_id:
        return "Claude"

    model_id = model_id.lower()

    # Map model IDs to friendly names
    if 'haiku' in model_id:
        return 'Haiku'
    elif 'sonnet' in model_id:
        return 'Sonnet'
    elif 'opus' in model_id:
        return 'Opus'
    elif 'claude-3' in model_id or 'claude' in model_id:
        # Extract the model name from claude-3-xxx format
        if 'claude-3' in model_id:
            parts = model_id.split('-')
            if len(parts) >= 3:
                return parts[2].capitalize()
        return 'Claude'

    return 'Claude'


def get_model_name():
    """
    Detect and return the current model name.

    Returns:
        str: Model name in format suitable for folder naming (e.g., "Haiku", "Sonnet")
    """
    # Try environment variable first
    model = detect_model_from_environment()
    if model:
        return extract_model_name_from_full_id(model)

    # Try Claude Code config
    model = detect_model_from_claude_code_config()
    if model:
        return extract_model_name_from_full_id(model)

    # Default fallback
    return 'Claude'


def main():
    """Print the detected model name for use in scripts."""
    model = get_model_name()
    print(model)


if __name__ == "__main__":
    main()
