#!/usr/bin/env python3
"""
Paper Analysis System - Interactive CLI
Provides terminal-based model selection and paper analysis launching.

Features:
- Interactive model selection
- Batch mode for multiple papers
- Resume support
- Parallel execution option
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# Local imports
from utils import load_env_file, load_config, setup_logging, logger


# =============================================================================
# MODEL CONFIGURATIONS
# =============================================================================

DIRECT_MODELS: Dict[str, Dict[str, Any]] = {
    "claude": {
        "display": "Claude (Anthropic API)",
        "env_key": "CLAUDE_MODEL",
        "api_key_env": "ANTHROPIC_API_KEY",
        "default": "claude-sonnet-4-20250514",
        "options": [
            ("claude-opus-4-20250514", "Opus (most capable)"),
            ("claude-sonnet-4-20250514", "Sonnet (balanced - recommended)"),
            ("claude-haiku-4-5-20251001", "Haiku (fast & cheap)"),
        ]
    },
    "gemini": {
        "display": "Google Gemini (Vertex AI / API)",
        "env_key": "GEMINI_MODEL",
        "api_key_env": "GOOGLE_API_KEY",
        "default": "gemini-2.0-flash-exp",
        "options": [
            ("gemini-2.0-flash-exp", "Gemini 2.0 Flash (latest)"),
            ("gemini-1.5-pro", "Gemini 1.5 Pro (capable)"),
            ("gemini-1.5-flash", "Gemini 1.5 Flash (fast)"),
        ]
    },
    "gpt": {
        "display": "OpenAI GPT (OpenAI API)",
        "env_key": "OPENAI_MODEL",
        "api_key_env": "OPENAI_API_KEY",
        "default": "gpt-4-turbo",
        "options": [
            ("gpt-4o", "GPT-4o (latest, multimodal)"),
            ("gpt-4-turbo", "GPT-4 Turbo (powerful)"),
            ("gpt-4o-mini", "GPT-4o Mini (fast & cheap)"),
        ]
    }
}

# OpenRouter models (sorted by tier: SOTA → mid → budget)
OPENROUTER_MODELS: List[Tuple[str, str]] = [
    # --- SOTA (best quality) ---
    ("anthropic/claude-opus-4.6",         "Claude Opus 4.6 (1M ctx, best quality)"),
    ("openai/gpt-5.4",                    "GPT-5.4 (1M ctx, latest OpenAI)"),
    # --- Mid-tier (good balance) ---
    ("google/gemini-3.1-pro-preview",     "Gemini 3.1 Pro (1M ctx, strong)"),
    ("moonshotai/kimi-k2.5",              "Kimi K2.5 (262K ctx, MoE 1T params)"),
    # --- Budget (cost-effective) ---
    ("deepseek/deepseek-v3.2",            "DeepSeek V3.2 (128K ctx, ultra-cheap)"),
    ("google/gemini-3.1-flash-lite-preview", "Gemini 3.1 Flash Lite (1M ctx, cheapest)"),
]


# =============================================================================
# TERMINAL UI CLASS
# =============================================================================

class TerminalUI:
    """Terminal UI for interactive model selection and launching."""

    @staticmethod
    def clear_screen() -> None:
        """Clear terminal screen."""
        os.system('clear' if os.name == 'posix' else 'cls')

    @staticmethod
    def print_header(title: str) -> None:
        """Print formatted header."""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")

    @staticmethod
    def print_section(title: str) -> None:
        """Print section separator."""
        print(f"\n> {title}")
        print("-" * 70)

    @staticmethod
    def print_success(msg: str) -> None:
        """Print success message."""
        print(f"\033[92m[OK]\033[0m {msg}")

    @staticmethod
    def print_info(msg: str) -> None:
        """Print info message."""
        print(f"\033[94m[i]\033[0m {msg}")

    @staticmethod
    def print_error(msg: str) -> None:
        """Print error message."""
        print(f"\033[91m[!]\033[0m {msg}")

    @staticmethod
    def print_warning(msg: str) -> None:
        """Print warning message."""
        print(f"\033[93m[?]\033[0m {msg}")

    @staticmethod
    def get_input(prompt: str, default: Optional[str] = None) -> Optional[str]:
        """Get user input with optional default."""
        if default:
            prompt += f" [{default}]: "
        else:
            prompt += ": "

        response = input(prompt).strip()
        return response if response else default

    @staticmethod
    def select_option(
        options: List[Tuple[str, str]],
        title: str = "Select an option"
    ) -> str:
        """Display menu and get user selection."""
        print(f"\n{title}:")
        print()

        for idx, (value, display) in enumerate(options, 1):
            print(f"  {idx}. {display}")

        print()
        while True:
            try:
                choice = input("Enter number: ").strip()
                if not choice:
                    continue
                idx = int(choice) - 1
                if 0 <= idx < len(options):
                    return options[idx][0]
                else:
                    print(f"Please enter a number between 1 and {len(options)}")
            except ValueError:
                print("Please enter a valid number")

    @staticmethod
    def confirm(prompt: str, default: bool = True) -> bool:
        """Ask for yes/no confirmation."""
        suffix = " [Y/n]: " if default else " [y/N]: "
        response = input(prompt + suffix).strip().lower()

        if not response:
            return default
        return response in ('y', 'yes')


# =============================================================================
# MODEL CONNECTOR CLASS
# =============================================================================

class ModelConnector:
    """Handle model connection and environment setup."""

    def __init__(self) -> None:
        self.model_type: Optional[str] = None
        self.model_id: Optional[str] = None
        self.api_key: Optional[str] = None

    def connect_direct_model(self) -> bool:
        """Connect to direct model (Claude, Gemini, GPT)."""
        ui = TerminalUI()

        ui.print_section("Direct Model Selection")

        # Show available providers
        providers = list(DIRECT_MODELS.keys())
        options = [(p, DIRECT_MODELS[p]["display"]) for p in providers]

        provider = ui.select_option(options, "Choose provider")

        # Show model variants
        model_info = DIRECT_MODELS[provider]
        model_id = ui.select_option(
            model_info["options"],
            f"Choose {provider.upper()} model"
        )

        # Get API key
        env_key_name = model_info["api_key_env"]
        api_key = os.environ.get(env_key_name)

        if not api_key:
            ui.print_info(f"API key not found in ${env_key_name}")
            print(f"\nGet your API key:")
            if provider == "claude":
                print("  -> https://console.anthropic.com/api_keys")
            elif provider == "gemini":
                print("  -> https://aistudio.google.com/app/apikey")
            elif provider == "gpt":
                print("  -> https://platform.openai.com/api-keys")

            api_key = ui.get_input("\nPaste your API key")

            if api_key:
                os.environ[env_key_name] = api_key
                ui.print_success(f"API key saved to ${env_key_name}")
            else:
                ui.print_error("API key required to proceed")
                return False

        self.model_type = provider
        self.model_id = model_id
        self.api_key = api_key

        ui.print_success(f"Connected to {provider.upper()}: {model_id}")
        return True

    def connect_openrouter(self) -> bool:
        """Connect to OpenRouter with model selection."""
        ui = TerminalUI()

        ui.print_section("OpenRouter Model Selection")

        # Show models
        model_id = ui.select_option(
            OPENROUTER_MODELS,
            "Choose OpenRouter model"
        )

        # Get API key
        api_key = os.environ.get("OPENROUTER_API_KEY")

        if not api_key:
            ui.print_info("API key not found in $OPENROUTER_API_KEY")
            print("\nGet your API key:")
            print("  -> https://openrouter.ai/keys")

            api_key = ui.get_input("\nPaste your OpenRouter API key")

            if api_key:
                os.environ["OPENROUTER_API_KEY"] = api_key
                ui.print_success("API key saved to $OPENROUTER_API_KEY")
            else:
                ui.print_error("API key required to proceed")
                return False

        self.model_type = "openrouter"
        self.model_id = model_id
        self.api_key = api_key

        ui.print_success(f"Connected to OpenRouter: {model_id}")
        return True

    def select_connection_method(self) -> bool:
        """Main menu for connection method."""
        ui = TerminalUI()

        ui.clear_screen()
        ui.print_header("PAPER ANALYSIS SYSTEM - Model Selector")

        options: List[Tuple[str, str]] = [
            ("direct", "Direct Connection (Claude, Gemini, or GPT)"),
            ("openrouter", "OpenRouter (200+ models)"),
            ("exit", "Exit"),
        ]

        choice = ui.select_option(options, "How would you like to connect?")

        if choice == "direct":
            return self.connect_direct_model()
        elif choice == "openrouter":
            return self.connect_openrouter()
        else:
            return False


# =============================================================================
# PAPER ANALYZER CLASS
# =============================================================================

class PaperAnalyzer:
    """Handle paper selection and analysis launching."""

    # Supported file extensions
    # Document formats (via PyMuPDF)
    PYMUPDF_EXTENSIONS = {'.pdf', '.xps', '.epub', '.mobi', '.fb2', '.cbz', '.svg'}
    # Plain text formats
    TEXT_EXTENSIONS = {'.txt', '.md', '.rst', '.tex'}
    # All supported extensions
    SUPPORTED_EXTENSIONS = PYMUPDF_EXTENSIONS | TEXT_EXTENSIONS

    def __init__(self, model_connector: ModelConnector) -> None:
        self.connector = model_connector
        self.ui = TerminalUI()
        self.system_dir = Path(__file__).parent
        self.papers_dir = self.system_dir / "papers"
        self.papers_dir.mkdir(exist_ok=True)

    def get_available_papers(self) -> List[Path]:
        """Get list of available paper files."""
        papers: List[Path] = []
        for ext in self.SUPPORTED_EXTENSIONS:
            papers.extend(self.papers_dir.glob(f"*{ext}"))
        return sorted(papers, key=lambda p: p.name.lower())

    def get_paper_path(self) -> Optional[str]:
        """Get paper file from user."""
        self.ui.print_section("Select Paper to Analyze")

        # List available papers
        papers = self.get_available_papers()

        if papers:
            self.ui.print_info(f"Found {len(papers)} paper(s) in {self.papers_dir}")
            print()

            options: List[Tuple[str, str]] = [(str(p), p.name) for p in papers]
            options.append(("manual", "Enter path manually"))

            choice = self.ui.select_option(options, "Choose paper")

            if choice == "manual":
                path = self.ui.get_input("\nEnter full path to paper")
                if path and Path(path).exists():
                    return path
                else:
                    self.ui.print_error(f"File not found: {path}")
                    return None
            else:
                return choice
        else:
            self.ui.print_info("No papers found in papers/ directory")
            self.ui.print_info(f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS)}")
            path = self.ui.get_input("\nEnter full path to paper")
            if path and Path(path).exists():
                return path
            else:
                self.ui.print_error(f"File not found: {path}")
                return None

    def get_multiple_papers(self) -> List[str]:
        """Get multiple paper files for batch mode."""
        self.ui.print_section("Batch Mode - Select Papers")

        papers = self.get_available_papers()
        selected: List[str] = []

        if not papers:
            self.ui.print_error("No papers found in papers/ directory")
            return []

        self.ui.print_info(f"Found {len(papers)} paper(s)")
        print("\nSelect papers to analyze (enter numbers separated by commas, or 'all'):")
        print()

        for idx, paper in enumerate(papers, 1):
            print(f"  {idx}. {paper.name}")

        print()
        choice = input("Enter selection: ").strip().lower()

        if choice == 'all':
            return [str(p) for p in papers]

        try:
            indices = [int(x.strip()) - 1 for x in choice.split(',')]
            for idx in indices:
                if 0 <= idx < len(papers):
                    selected.append(str(papers[idx]))
                else:
                    self.ui.print_warning(f"Invalid index: {idx + 1}")
        except ValueError:
            self.ui.print_error("Invalid input. Please enter numbers separated by commas.")
            return []

        return selected

    def launch_analysis(
        self,
        paper_path: str,
        parallel: bool = False,
        resume: bool = False
    ) -> bool:
        """Launch the paper analysis."""
        self.ui.print_section("Launching Analysis")

        # Prepare environment
        env = os.environ.copy()

        if self.connector.model_type == "openrouter":
            env["OPENROUTER_API_KEY"] = self.connector.api_key or ""
            env["OPENROUTER_MODEL"] = self.connector.model_id or ""
        else:
            model_info = DIRECT_MODELS.get(self.connector.model_type or "", {})
            api_key_env = model_info.get("api_key_env", "")
            model_env = model_info.get("env_key", "")
            env[api_key_env] = self.connector.api_key or ""
            env[model_env] = self.connector.model_id or ""

        # Show info
        self.ui.print_info(f"Paper: {paper_path}")
        self.ui.print_info(f"Model: {self.connector.model_id}")
        self.ui.print_info(f"Type: {(self.connector.model_type or '').upper()}")
        if parallel:
            self.ui.print_info("Mode: Parallel execution")
        if resume:
            self.ui.print_info("Mode: Resuming from checkpoint")
        print()

        # Build command
        orchestrator_path = self.system_dir / "orchestrator.py"
        cmd = [sys.executable, str(orchestrator_path), paper_path]

        if parallel:
            cmd.append("--parallel")
        if resume:
            cmd.append("--resume")

        try:
            self.ui.print_info("Starting analysis...")
            print()

            result = subprocess.run(
                cmd,
                env=env,
                cwd=str(self.system_dir)
            )

            if result.returncode == 0:
                self.ui.print_success("Analysis completed successfully!")
            else:
                self.ui.print_error(f"Analysis failed with code {result.returncode}")

            return result.returncode == 0

        except Exception as e:
            self.ui.print_error(f"Failed to launch analysis: {e}")
            return False

    def launch_batch_analysis(
        self,
        paper_paths: List[str],
        parallel: bool = False
    ) -> Dict[str, bool]:
        """Launch analysis for multiple papers."""
        results: Dict[str, bool] = {}

        self.ui.print_section(f"Batch Analysis - {len(paper_paths)} papers")

        for idx, paper_path in enumerate(paper_paths, 1):
            print()
            self.ui.print_info(f"[{idx}/{len(paper_paths)}] Analyzing: {Path(paper_path).name}")
            print("-" * 50)

            success = self.launch_analysis(paper_path, parallel=parallel)
            results[paper_path] = success

            if not success:
                if not self.ui.confirm("\nContinue with remaining papers?"):
                    break

        # Summary
        print()
        self.ui.print_section("Batch Analysis Summary")
        successful = sum(1 for v in results.values() if v)
        self.ui.print_info(f"Completed: {successful}/{len(results)}")

        for path, success in results.items():
            status = "\033[92m[OK]\033[0m" if success else "\033[91m[FAIL]\033[0m"
            print(f"  {status} {Path(path).name}")

        return results


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main() -> None:
    """Main entry point."""
    # Load .env file first (doesn't override existing environment variables)
    load_env_file()

    ui = TerminalUI()

    try:
        # Step 1: Connect to model
        connector = ModelConnector()
        if not connector.select_connection_method():
            ui.print_info("Connection cancelled")
            sys.exit(0)

        # Step 2: Select mode
        analyzer = PaperAnalyzer(connector)

        ui.print_section("Analysis Mode")
        mode_options: List[Tuple[str, str]] = [
            ("single", "Analyze single paper"),
            ("batch", "Batch mode (multiple papers)"),
        ]
        mode = ui.select_option(mode_options, "Choose mode")

        # Step 3: Execution options
        ui.print_section("Execution Options")
        parallel = ui.confirm("Run agents in parallel? (faster, uses more API quota)", default=False)

        if mode == "batch":
            # Batch mode
            paper_paths = analyzer.get_multiple_papers()
            if not paper_paths:
                sys.exit(1)

            analyzer.launch_batch_analysis(paper_paths, parallel=parallel)
            print("\nBatch analysis complete!")
            sys.exit(0)

        # Single paper mode
        paper_path = analyzer.get_paper_path()
        if not paper_path:
            sys.exit(1)

        # Main Loop
        while True:
            # Check for existing state (resume option)
            resume = False
            state_file = analyzer.system_dir / "results" / ".analysis_state.json"
            # Note: actual state check would need paper-specific path

            success = analyzer.launch_analysis(paper_path, parallel=parallel, resume=resume)

            if success:
                ui.print_success("Analysis completed successfully!")
                ui.print_info("Results saved to: results/{PaperName}{Date}{Model}/")
                ui.print_info("Read: final_synthesis.md (technical analysis + public digests)")
            else:
                ui.print_error("Analysis failed.")
                if ui.confirm("Retry with resume?"):
                    analyzer.launch_analysis(paper_path, parallel=parallel, resume=True)
                    continue

            print()

            # Post-Analysis Menu
            options: List[Tuple[str, str]] = [
                ("retry", "One more time? (Re-run with same settings)"),
                ("model", "Change the model?"),
                ("file", "New file?"),
                ("batch", "Batch mode (multiple papers)?"),
                ("exit", "Exit"),
            ]

            choice = ui.select_option(options, "What would you like to do next?")

            if choice == "retry":
                continue

            elif choice == "model":
                if not connector.select_connection_method():
                    continue

            elif choice == "file":
                new_path = analyzer.get_paper_path()
                if new_path:
                    paper_path = new_path
                continue

            elif choice == "batch":
                paper_paths = analyzer.get_multiple_papers()
                if paper_paths:
                    analyzer.launch_batch_analysis(paper_paths, parallel=parallel)
                continue

            elif choice == "exit":
                print("\nGoodbye!")
                sys.exit(0)

    except KeyboardInterrupt:
        print("\n\nAnalysis cancelled by user")
        sys.exit(0)
    except Exception as e:
        ui.print_error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
