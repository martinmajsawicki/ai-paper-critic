#!/usr/bin/env python3
"""
Shared utilities for Paper Analysis System.
Contains common functions used across modules.
"""

import json
import logging
import os
import time
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TypeVar, Union
from functools import wraps


# Type variable for generic retry decorator
T = TypeVar('T')


# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    name: str = "paper_analysis"
) -> logging.Logger:
    """
    Configure and return a logger instance.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path to write logs to
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Clear existing handlers
    logger.handlers = []

    # Console handler with colors
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)

    # Custom formatter with colors for terminal
    class ColoredFormatter(logging.Formatter):
        """Custom formatter with ANSI color codes."""

        COLORS = {
            'DEBUG': '\033[36m',     # Cyan
            'INFO': '\033[94m',      # Blue
            'WARNING': '\033[93m',   # Yellow
            'ERROR': '\033[91m',     # Red
            'CRITICAL': '\033[95m',  # Magenta
            'SUCCESS': '\033[92m',   # Green (custom)
            'AGENT': '\033[95m',     # Magenta
        }
        RESET = '\033[0m'

        def format(self, record: logging.LogRecord) -> str:
            color = self.COLORS.get(record.levelname, '')
            record.levelname = f"{color}{record.levelname}{self.RESET}"
            return super().format(record)

    console_format = ColoredFormatter(
        '%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)

    return logger


# Global logger instance
logger = setup_logging()


# =============================================================================
# ENVIRONMENT CONFIGURATION
# =============================================================================

def load_env_file(env_path: Optional[Union[str, Path]] = None) -> Dict[str, str]:
    """
    Load environment variables from .env file.

    Args:
        env_path: Path to .env file. Defaults to .env in current directory.

    Returns:
        Dictionary of loaded environment variables.

    Note:
        Does not override existing environment variables.
    """
    env_file = Path(env_path) if env_path else Path(".env")
    loaded_vars: Dict[str, str] = {}

    if not env_file.exists():
        logger.debug(f"No .env file found at {env_file}")
        return loaded_vars

    with open(env_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()

            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue

            if '=' not in line:
                logger.warning(f".env line {line_num}: Invalid format (no '=' found)")
                continue

            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip()

            # Remove quotes if present
            if value and value[0] in ('"', "'") and value[-1] == value[0]:
                value = value[1:-1]

            # Don't override existing environment variables
            if key not in os.environ:
                os.environ[key] = value
                loaded_vars[key] = value
                logger.debug(f"Loaded env var: {key}")
            else:
                logger.debug(f"Skipped {key} (already set)")

    if loaded_vars:
        logger.info(f"Loaded {len(loaded_vars)} variables from {env_file}")

    return loaded_vars


# =============================================================================
# RETRY LOGIC WITH EXPONENTIAL BACKOFF
# =============================================================================

class RetryError(Exception):
    """Raised when all retry attempts fail."""

    def __init__(self, message: str, last_exception: Exception, attempts: int):
        super().__init__(message)
        self.last_exception = last_exception
        self.attempts = attempts


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    retryable_exceptions: tuple = (urllib.error.URLError, urllib.error.HTTPError, TimeoutError),
    retryable_status_codes: tuple = (429, 500, 502, 503, 504),
) -> Callable:
    """
    Decorator for retrying functions with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential backoff calculation
        retryable_exceptions: Tuple of exception types to retry on
        retryable_status_codes: HTTP status codes that trigger retry

    Returns:
        Decorated function with retry logic

    Example:
        @retry_with_backoff(max_retries=3, base_delay=1.0)
        def call_api(url):
            return urllib.request.urlopen(url)
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exception: Optional[Exception] = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)

                except retryable_exceptions as e:
                    last_exception = e

                    # Check if it's an HTTP error with retryable status code
                    if isinstance(e, urllib.error.HTTPError):
                        if e.code not in retryable_status_codes:
                            # Non-retryable HTTP error (e.g., 401, 403, 404)
                            raise

                    if attempt < max_retries:
                        # Calculate delay with exponential backoff + jitter
                        delay = min(
                            base_delay * (exponential_base ** attempt),
                            max_delay
                        )
                        # Add jitter (10-30% random variation)
                        import random
                        jitter = delay * random.uniform(0.1, 0.3)
                        delay += jitter

                        logger.warning(
                            f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                            f"Retrying in {delay:.1f}s..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"All {max_retries + 1} attempts failed for {func.__name__}"
                        )

            raise RetryError(
                f"Failed after {max_retries + 1} attempts",
                last_exception,  # type: ignore
                max_retries + 1
            )

        return wrapper
    return decorator


# =============================================================================
# API REQUEST HELPERS
# =============================================================================

@retry_with_backoff(max_retries=3, base_delay=2.0)
def make_api_request(
    url: str,
    headers: Dict[str, str],
    data: Union[str, bytes, Dict],
    timeout: int = 300,
    method: str = "POST"
) -> Dict[str, Any]:
    """
    Make an HTTP API request with retry logic.

    Args:
        url: API endpoint URL
        headers: Request headers
        data: Request body (dict will be JSON-encoded)
        timeout: Request timeout in seconds
        method: HTTP method

    Returns:
        Parsed JSON response

    Raises:
        RetryError: If all retry attempts fail
        ValueError: If response is not valid JSON
    """
    # Encode data if needed
    if isinstance(data, dict):
        data = json.dumps(data)
    if isinstance(data, str):
        data = data.encode('utf-8')

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method
    )

    with urllib.request.urlopen(req, timeout=timeout) as response:
        result = json.loads(response.read().decode('utf-8'))
        return result


# =============================================================================
# PROGRESS INDICATION
# =============================================================================

class ProgressIndicator:
    """Simple progress indicator for long-running operations."""

    SPINNER_CHARS = ['|', '/', '-', '\\']

    def __init__(self, message: str = "Processing"):
        self.message = message
        self.start_time: Optional[float] = None
        self.spinner_idx = 0
        self._running = False

    def start(self) -> None:
        """Start the progress indicator."""
        self.start_time = time.time()
        self._running = True
        self._print_status()

    def update(self, message: Optional[str] = None) -> None:
        """Update the progress indicator."""
        if message:
            self.message = message
        self.spinner_idx = (self.spinner_idx + 1) % len(self.SPINNER_CHARS)
        self._print_status()

    def stop(self, final_message: Optional[str] = None) -> float:
        """
        Stop the progress indicator.

        Returns:
            Elapsed time in seconds
        """
        self._running = False
        elapsed = time.time() - self.start_time if self.start_time else 0

        # Clear the line and print final message
        print('\r' + ' ' * 80 + '\r', end='')
        if final_message:
            print(final_message)

        return elapsed

    def _print_status(self) -> None:
        """Print current status with spinner and elapsed time."""
        if not self.start_time:
            return

        elapsed = time.time() - self.start_time
        spinner = self.SPINNER_CHARS[self.spinner_idx]

        # Format elapsed time
        if elapsed < 60:
            time_str = f"{elapsed:.0f}s"
        else:
            mins = int(elapsed // 60)
            secs = int(elapsed % 60)
            time_str = f"{mins}m {secs}s"

        status = f"\r{spinner} {self.message}... [{time_str}]"
        print(status, end='', flush=True)


class ProgressTimer:
    """Context manager for timing operations with progress indication."""

    def __init__(self, operation_name: str, logger_instance: Optional[logging.Logger] = None):
        self.operation_name = operation_name
        self.logger = logger_instance or logger
        self.start_time: Optional[float] = None
        self.indicator = ProgressIndicator(operation_name)

    def __enter__(self) -> 'ProgressTimer':
        self.start_time = time.time()
        self.indicator.start()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        elapsed = self.indicator.stop()

        if exc_type is None:
            self.logger.info(f"{self.operation_name} completed in {elapsed:.1f}s")
        else:
            self.logger.error(f"{self.operation_name} failed after {elapsed:.1f}s: {exc_val}")

    def update(self, message: str) -> None:
        """Update progress message."""
        self.indicator.update(message)


# =============================================================================
# PAPER CONTENT VALIDATION
# =============================================================================

class PaperValidationError(Exception):
    """Raised when paper content validation fails."""
    pass


def validate_paper_content(
    content: str,
    min_length: int = 1000,
    min_words: int = 200,
    max_garbage_ratio: float = 0.3
) -> Dict[str, Any]:
    """
    Validate extracted paper content.

    Args:
        content: Extracted text content
        min_length: Minimum character count
        min_words: Minimum word count
        max_garbage_ratio: Maximum ratio of non-alphanumeric characters

    Returns:
        Validation report dictionary

    Raises:
        PaperValidationError: If content fails critical validation
    """
    report: Dict[str, Any] = {
        'valid': True,
        'warnings': [],
        'stats': {}
    }

    # Basic stats
    char_count = len(content)
    word_count = len(content.split())
    line_count = len(content.splitlines())

    report['stats'] = {
        'characters': char_count,
        'words': word_count,
        'lines': line_count
    }

    # Check if empty
    if not content.strip():
        raise PaperValidationError("Paper content is empty")

    # Check minimum length
    if char_count < min_length:
        raise PaperValidationError(
            f"Paper content too short ({char_count} chars, minimum {min_length}). "
            "PDF extraction may have failed."
        )

    # Check minimum words
    if word_count < min_words:
        raise PaperValidationError(
            f"Paper has too few words ({word_count}, minimum {min_words}). "
            "Content may be corrupted or extraction failed."
        )

    # Check for garbage content (too many non-alphanumeric characters)
    alphanumeric = sum(1 for c in content if c.isalnum() or c.isspace())
    garbage_ratio = 1 - (alphanumeric / char_count) if char_count > 0 else 0

    report['stats']['garbage_ratio'] = garbage_ratio

    if garbage_ratio > max_garbage_ratio:
        report['warnings'].append(
            f"High garbage ratio ({garbage_ratio:.1%}). "
            "PDF may contain mostly images or special characters."
        )

    # Check for common PDF extraction issues
    if content.count('\x00') > 0:
        report['warnings'].append("Content contains null bytes (binary data detected)")
        content = content.replace('\x00', '')

    # Check for repeated characters (OCR artifacts)
    import re
    if re.search(r'(.)\1{20,}', content):
        report['warnings'].append("Detected repeated characters (possible OCR artifacts)")

    # Check for suspiciously short lines (might be figure captions only)
    lines = content.splitlines()
    short_lines = sum(1 for line in lines if len(line.strip()) < 20)
    if lines and short_lines / len(lines) > 0.7:
        report['warnings'].append(
            "Most lines are very short. Paper may contain mostly headers/captions."
        )

    # Log warnings
    for warning in report['warnings']:
        logger.warning(f"Paper validation: {warning}")

    if report['warnings']:
        report['valid'] = False  # Valid but with warnings

    return report


# =============================================================================
# CONFIGURATION MANAGEMENT
# =============================================================================

DEFAULT_CONFIG = {
    'temperature': 0.7,
    'max_tokens': {
        'default': 8192,
        'anthropic': 8192,
        'openai': 8192,
        'gemini': 8192,
        'openrouter': 8192
    },
    'timeout': 300,
    'retry': {
        'max_retries': 3,
        'base_delay': 2.0,
        'max_delay': 60.0
    },
    'agents': {
        'run_parallel': False,
        'parallel_workers': 3,
        'conditional_agent_2': True
    },
    'validation': {
        'min_paper_length': 1000,
        'min_paper_words': 200,
        'max_garbage_ratio': 0.3
    },
    'logging': {
        'level': 'INFO',
        'file': None
    }
}


def load_config(config_path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file with defaults.

    Args:
        config_path: Path to config.yaml. Defaults to config.yaml in current directory.

    Returns:
        Merged configuration dictionary (file config overrides defaults)
    """
    config = DEFAULT_CONFIG.copy()

    # Deep copy nested dicts
    import copy
    config = copy.deepcopy(DEFAULT_CONFIG)

    config_file = Path(config_path) if config_path else Path("config.yaml")

    if config_file.exists():
        try:
            # Try to use PyYAML if available
            import yaml
            with open(config_file, 'r', encoding='utf-8') as f:
                file_config = yaml.safe_load(f) or {}

            # Deep merge
            _deep_merge(config, file_config)
            logger.info(f"Loaded configuration from {config_file}")

        except ImportError:
            # Fallback: try JSON format
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                _deep_merge(config, file_config)
                logger.info(f"Loaded configuration from {config_file} (JSON format)")
            except json.JSONDecodeError:
                logger.warning(
                    f"Could not parse {config_file}. "
                    "Install PyYAML for YAML support: pip install pyyaml"
                )
    else:
        logger.debug(f"No config file found at {config_file}, using defaults")

    return config


def _deep_merge(base: Dict, override: Dict) -> None:
    """Deep merge override dict into base dict (in-place)."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


def save_default_config(path: Optional[Union[str, Path]] = None) -> Path:
    """
    Save default configuration to a YAML file.

    Args:
        path: Output path. Defaults to config.yaml in current directory.

    Returns:
        Path to saved config file
    """
    config_file = Path(path) if path else Path("config.yaml")

    # Generate YAML-like format manually (no dependency)
    yaml_content = """# Paper Analysis System Configuration
# ====================================

# API settings
temperature: 0.7

# Maximum tokens for responses (adjust for longer outputs)
max_tokens:
  default: 8192
  anthropic: 8192
  openai: 8192
  gemini: 8192
  openrouter: 8192

# Request timeout in seconds
timeout: 300

# Retry settings for API calls
retry:
  max_retries: 3
  base_delay: 2.0
  max_delay: 60.0

# Agent execution settings
agents:
  # Run agents 1-6 in parallel (faster but uses more API quota)
  run_parallel: false
  # Number of parallel workers (if run_parallel is true)
  parallel_workers: 3
  # Skip Agent 2 for non-LLM papers (requires Agent 0 routing)
  conditional_agent_2: true

# Paper validation settings
validation:
  min_paper_length: 1000
  min_paper_words: 200
  max_garbage_ratio: 0.3

# Logging settings
logging:
  level: INFO
  # Uncomment to log to file:
  # file: paper_analysis.log
"""

    with open(config_file, 'w', encoding='utf-8') as f:
        f.write(yaml_content)

    logger.info(f"Saved default configuration to {config_file}")
    return config_file


# =============================================================================
# STATE MANAGEMENT (RESUME CAPABILITY)
# =============================================================================

class AnalysisState:
    """
    Manages analysis state for resume capability.

    Saves state after each agent completes, allowing resumption
    if the analysis is interrupted.
    """

    STATE_FILENAME = ".analysis_state.json"

    def __init__(self, results_dir: Path):
        self.results_dir = Path(results_dir)
        self.state_file = self.results_dir / self.STATE_FILENAME
        self.state: Dict[str, Any] = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        """Load existing state or create new."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not load state file: {e}")

        return {
            'version': 1,
            'started_at': None,
            'completed_agents': [],
            'paper_type': None,
            'routing_decisions': None,
            'last_agent': None,
            'status': 'not_started'
        }

    def _save_state(self) -> None:
        """Save current state to file."""
        self.results_dir.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, indent=2)

    def start_analysis(self, paper_path: str, model_id: str) -> None:
        """Mark analysis as started."""
        self.state['started_at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        self.state['paper_path'] = paper_path
        self.state['model_id'] = model_id
        self.state['status'] = 'in_progress'
        self._save_state()
        logger.debug(f"Analysis state initialized at {self.results_dir}")

    def mark_agent_complete(
        self,
        agent_number: int,
        output_file: str,
        duration: float
    ) -> None:
        """Mark an agent as completed."""
        self.state['completed_agents'].append({
            'agent': agent_number,
            'output_file': output_file,
            'duration': duration,
            'completed_at': time.strftime('%Y-%m-%d %H:%M:%S')
        })
        self.state['last_agent'] = agent_number
        self._save_state()
        logger.debug(f"Agent {agent_number} marked complete")

    def mark_agent_failed(self, agent_number: int, error: str) -> None:
        """Record a per-agent failure without aborting the whole analysis."""
        self.state.setdefault('failed_agents', []).append({
            'agent': agent_number,
            'error': error,
            'failed_at': time.strftime('%Y-%m-%d %H:%M:%S')
        })
        self._save_state()
        logger.warning(f"Agent {agent_number} marked as failed (pipeline continues)")

    def set_paper_type(self, paper_type: str, routing: Dict[str, str]) -> None:
        """Store paper type and routing decisions from Agent 0."""
        self.state['paper_type'] = paper_type
        self.state['routing_decisions'] = routing
        self._save_state()

    def mark_complete(self) -> None:
        """Mark entire analysis as complete."""
        self.state['status'] = 'completed'
        self.state['completed_at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        self._save_state()
        logger.info("Analysis marked as complete")

    def mark_failed(self, error: str) -> None:
        """Mark analysis as failed."""
        self.state['status'] = 'failed'
        self.state['error'] = error
        self.state['failed_at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        self._save_state()

    def get_completed_agents(self) -> List[int]:
        """Get list of completed agent numbers."""
        return [a['agent'] for a in self.state.get('completed_agents', [])]

    def can_resume(self) -> bool:
        """Check if analysis can be resumed."""
        return (
            self.state['status'] == 'in_progress' and
            len(self.state.get('completed_agents', [])) > 0
        )

    def get_resume_info(self) -> Optional[Dict[str, Any]]:
        """Get information needed to resume analysis."""
        if not self.can_resume():
            return None

        completed = self.get_completed_agents()
        return {
            'completed_agents': completed,
            'next_agent': max(completed) + 1 if completed else 1,
            'paper_type': self.state.get('paper_type'),
            'routing_decisions': self.state.get('routing_decisions'),
            'paper_path': self.state.get('paper_path'),
            'model_id': self.state.get('model_id')
        }

    def cleanup(self) -> None:
        """Remove state file (after successful completion)."""
        if self.state_file.exists():
            self.state_file.unlink()
            logger.debug("Cleaned up state file")


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def format_duration(seconds: float) -> str:
    """Format duration in human-readable form."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}m {secs}s"
    else:
        hours = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        return f"{hours}h {mins}m"


def get_file_size_str(path: Union[str, Path]) -> str:
    """Get human-readable file size."""
    size = Path(path).stat().st_size
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"
