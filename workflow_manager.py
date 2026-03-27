#!/usr/bin/env python3
"""
Workflow Manager for Paper Analysis System
Manages paper reading, result directories, and agent outputs.
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


def _detect_model() -> str:
    """
    Auto-detect model name from environment or defaults to Claude.

    Returns:
        Friendly model name (e.g., 'Haiku', 'Sonnet', 'Opus', 'Claude')
    """
    # Try to import and use detect_model if available
    try:
        script_dir = Path(__file__).parent
        detect_model_path = script_dir / 'detect_model.py'
        if detect_model_path.exists():
            from detect_model import get_model_name
            return get_model_name()
    except (ImportError, Exception):
        pass

    # Fallback: check common environment variables
    for var in ['CLAUDE_MODEL', 'ANTHROPIC_MODEL', 'MODEL_NAME']:
        if var in os.environ:
            model_id = os.environ[var].lower()
            if 'haiku' in model_id:
                return 'Haiku'
            elif 'sonnet' in model_id:
                return 'Sonnet'
            elif 'opus' in model_id:
                return 'Opus'
            return os.environ[var]

    return 'Claude'


class WorkflowManager:
    """
    Manages the paper analysis workflow.

    Handles:
    - Paper reading (PDF, EPUB, XPS, and text formats)
    - Result directory creation
    - Agent output storage
    - Analysis status tracking
    """

    # Supported file extensions
    # Document formats (via PyMuPDF)
    PYMUPDF_EXTENSIONS = {'.pdf', '.xps', '.epub', '.mobi', '.fb2', '.cbz', '.svg'}
    # Plain text formats
    TEXT_EXTENSIONS = {'.txt', '.md', '.rst', '.tex'}
    # All supported extensions
    SUPPORTED_EXTENSIONS = PYMUPDF_EXTENSIONS | TEXT_EXTENSIONS

    def __init__(
        self,
        paper_path: Union[str, Path],
        model_name: Optional[str] = None
    ) -> None:
        """
        Initialize the workflow manager.

        Args:
            paper_path: Path to the paper file
            model_name: Optional model name for folder naming

        Raises:
            FileNotFoundError: If paper file doesn't exist
        """
        self.paper_path = Path(paper_path)
        self.script_dir = Path(__file__).parent

        if not self.paper_path.exists():
            raise FileNotFoundError(f"Paper not found: {self.paper_path}")

        # Auto-detect model if not provided
        self.model_name = model_name if model_name else _detect_model()
        self.paper_id = self._generate_paper_id()
        self.results_dir = self.script_dir / "results" / self.paper_id
        self.agent_outputs: Dict[int, str] = {}

    @staticmethod
    def _sanitize_paper_name(name: str, max_len: int = 50) -> str:
        """
        Sanitize paper filename for use as directory name.

        Removes URL artifacts, special characters, and truncates cleanly.

        Args:
            name: Raw paper filename (without extension)
            max_len: Maximum character length

        Returns:
            Clean, filesystem-safe name
        """
        # Remove URL artifacts
        name = re.sub(r'https?:?/?/?', '', name)
        name = re.sub(r'arxiv\.org[:/]+(abs|pdf)[:/]+', '', name)
        # Remove special characters except spaces, hyphens, alphanumeric
        name = re.sub(r'[^\w\s-]', '', name)
        # Collapse whitespace and newlines into hyphens
        name = re.sub(r'\s+', '-', name.strip())
        # Remove consecutive hyphens
        name = re.sub(r'-{2,}', '-', name)
        # Strip leading/trailing hyphens
        name = name.strip('-')
        # Truncate without cutting mid-word
        if len(name) > max_len:
            name = name[:max_len].rsplit('-', 1)[0]
        return name or 'unnamed-paper'

    def _generate_paper_id(self) -> str:
        """
        Generate unique paper ID in format: {SanitizedName}_{DDMMYYYY}_{Model}.

        Returns:
            Unique identifier string
        """
        paper_name = self._sanitize_paper_name(self.paper_path.stem)
        # Format: DDMMYYYY
        date_str = datetime.now().strftime("%d%m%Y")
        # Capitalize model name (e.g., "Haiku", "Sonnet")
        model_short = self.model_name.capitalize()
        return f"{paper_name}_{date_str}_{model_short}"

    def read_paper(self) -> str:
        """
        Read and return paper content.

        Supports:
        - Document formats via PyMuPDF: PDF, XPS, EPUB, MOBI, FB2, CBZ, SVG
        - Text formats: TXT, MD, RST, TEX

        Returns:
            Paper content as string

        Raises:
            FileNotFoundError: If paper file doesn't exist
            ImportError: If PyMuPDF is not installed for document files
            ValueError: If file format is not supported
            Exception: If document reading fails
        """
        if not self.paper_path.exists():
            raise FileNotFoundError(f"Paper not found: {self.paper_path}")

        suffix = self.paper_path.suffix.lower()

        # Handle document formats via PyMuPDF
        if suffix in self.PYMUPDF_EXTENSIONS:
            try:
                import fitz  # PyMuPDF

                doc = fitz.open(self.paper_path)
                text = ""
                for page in doc:
                    text += page.get_text()
                doc.close()

                return text

            except ImportError:
                raise ImportError(
                    "PyMuPDF is required for document support. "
                    "Install it with: pip install pymupdf"
                )
            except Exception as e:
                raise Exception(f"Failed to read document: {e}")

        # Handle text formats
        if suffix in self.TEXT_EXTENSIONS:
            with open(self.paper_path, 'r', encoding='utf-8') as f:
                return f.read()

        # Unsupported format
        supported = ', '.join(sorted(self.SUPPORTED_EXTENSIONS))
        raise ValueError(
            f"Unsupported file format: {suffix}. "
            f"Supported formats: {supported}"
        )

    def get_agent_prompt(self, agent_number: int) -> str:
        """
        Get prompt for specified agent.

        Args:
            agent_number: Agent number (0-7)

        Returns:
            Agent prompt content

        Raises:
            FileNotFoundError: If agent prompt file doesn't exist
        """
        agent_files: Dict[int, str] = {
            0: "agent_00_orchestrator.md",
            1: "agent_1_methodology.md",
            2: "agent_2_prompts.md",
            3: "agent_3_benchmarks.md",
            4: "agent_4_safety.md",
            5: "agent_5_reproducibility.md",
            6: "agent_6_conclusions.md",
            7: "agent_7_synthesis.md"
        }

        agent_path = self.script_dir / "agents" / agent_files[agent_number]

        if not agent_path.exists():
            raise FileNotFoundError(f"Agent prompt not found: {agent_path}")

        with open(agent_path, 'r', encoding='utf-8') as f:
            return f.read()

    def save_agent_output(
        self,
        agent_number: int,
        output: Union[str, Dict[str, Any]]
    ) -> str:
        """
        Save agent output to results directory as markdown.

        Args:
            agent_number: Agent number (0-7)
            output: Agent output (string or dict)

        Returns:
            Path to saved output file
        """
        self.results_dir.mkdir(parents=True, exist_ok=True)

        if agent_number == 7:
            filename = "final_synthesis.md"
        elif agent_number == 0:
            filename = "agent_00_orchestrator.md"
        else:
            filename = f"agent_{agent_number}_output.md"

        output_path = self.results_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            # If output is already markdown, write as-is
            if isinstance(output, str):
                f.write(output)
            else:
                # If output is JSON/dict, convert to markdown
                if isinstance(output, dict):
                    f.write(self._dict_to_markdown(output, agent_number))
                else:
                    f.write(str(output))

        self.agent_outputs[agent_number] = output if isinstance(output, str) else str(output)
        return str(output_path)

    def _dict_to_markdown(self, data: Dict[str, Any], agent_number: int) -> str:
        """
        Convert JSON dict to readable markdown format.

        Args:
            data: Dictionary to convert
            agent_number: Agent number for header

        Returns:
            Markdown formatted string
        """
        agent_names: Dict[int, str] = {
            0: "Orchestrator and Preprocessing",
            1: "Methodology and Representation",
            2: "Prompt and Instruction Architecture",
            3: "Benchmark and Task-Ecology",
            4: "Safety, Bias, and Threat Model",
            5: "Reproducibility and Evidence Quality",
            6: "Conclusions, Claims, Interpretive Scope",
            7: "Final Synthesis"
        }

        agent_name = agent_names.get(agent_number, f"Agent {agent_number}")
        md = f"# Agent {agent_number}: {agent_name}\n\n"

        # Add JSON content in a code block with pretty formatting
        md += "## Analysis Output\n\n```json\n"
        md += json.dumps(data, indent=2, ensure_ascii=False)
        md += "\n```\n\n"

        # Add summary of key findings if available
        md += "## Key Fields\n\n"
        for key, value in data.items():
            if isinstance(value, (str, int, float, bool)):
                md += f"- **{key}**: {value}\n"
            elif isinstance(value, list) and len(value) <= 5:
                md += f"- **{key}**: {', '.join(str(v) for v in value)}\n"
            elif isinstance(value, dict):
                md += f"- **{key}**: {len(value)} items\n"

        return md

    def get_analysis_status(self) -> Dict[str, Any]:
        """
        Get current analysis status.

        Returns:
            Status dictionary with paper_id, paths, and progress
        """
        return {
            "paper_id": self.paper_id,
            "paper_path": str(self.paper_path),
            "results_dir": str(self.results_dir),
            "completed_agents": list(self.agent_outputs.keys()),
            "total_agents": 7
        }

    def get_all_outputs(self) -> Dict[int, str]:
        """
        Get all collected agent outputs.

        Returns:
            Dictionary mapping agent numbers to outputs
        """
        return self.agent_outputs

    def load_existing_outputs(self) -> Dict[int, str]:
        """
        Load existing agent outputs from results directory.

        Returns:
            Dictionary mapping agent numbers to outputs
        """
        outputs: Dict[int, str] = {}

        if not self.results_dir.exists():
            return outputs

        # Map filenames to agent numbers
        for agent_num in range(0, 8):
            if agent_num == 7:
                filename = "final_synthesis.md"
            elif agent_num == 0:
                filename = "agent_00_orchestrator.md"
            else:
                filename = f"agent_{agent_num}_output.md"

            output_path = self.results_dir / filename
            if output_path.exists():
                with open(output_path, 'r', encoding='utf-8') as f:
                    outputs[agent_num] = f.read()

        return outputs


def main() -> None:
    """Main entry point for CLI usage."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python workflow_manager.py <paper_path> init")
        print("  python workflow_manager.py <paper_path> get-prompt <agent_number>")
        print("  python workflow_manager.py <paper_path> save-output <agent_number> <output_file>")
        print("  python workflow_manager.py <paper_path> status")
        sys.exit(1)

    paper_path = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "init"

    try:
        wm = WorkflowManager(paper_path)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    if command == "init":
        print(json.dumps({
            "paper_id": wm.paper_id,
            "results_dir": str(wm.results_dir),
            "message": "Workflow initialized"
        }, indent=2))

    elif command == "get-prompt":
        if len(sys.argv) < 4:
            print("Error: agent_number required")
            sys.exit(1)
        agent_num = int(sys.argv[3])
        prompt = wm.get_agent_prompt(agent_num)
        print(prompt)

    elif command == "status":
        status = wm.get_analysis_status()
        print(json.dumps(status, indent=2))

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
