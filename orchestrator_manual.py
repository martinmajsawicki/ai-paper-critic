#!/usr/bin/env python3
"""
Paper Analysis Orchestrator
Runs 7 specialized agents sequentially to analyze scientific papers.
Uses WorkflowManager for intelligent folder naming and markdown output.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from workflow_manager import WorkflowManager


def read_file(filepath):
    """Read file content, handling various formats."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def load_agent_prompt(agent_number):
    """Load agent prompt from the agents directory."""
    script_dir = Path(__file__).parent
    agent_files = {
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


def create_agent_task_prompt(agent_number, paper_content, previous_outputs=None):
    """Create the complete prompt for an agent."""
    agent_prompt = load_agent_prompt(agent_number)

    if agent_number == 7:
        # Agent 7 receives all previous outputs
        prompt = f"{agent_prompt}\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "PAPER CONTENT\n"
        prompt += "=" * 80 + "\n\n"
        prompt += paper_content + "\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "AGENT OUTPUTS (1-6)\n"
        prompt += "=" * 80 + "\n\n"

        for i, output in enumerate(previous_outputs, 1):
            prompt += f"\n### AGENT {i} OUTPUT:\n\n"
            prompt += output + "\n\n"

        return prompt
    else:
        # Agents 1-6 receive only the paper
        prompt = f"{agent_prompt}\n\n"
        prompt += "=" * 80 + "\n"
        prompt += "PAPER TO ANALYZE\n"
        prompt += "=" * 80 + "\n\n"
        prompt += paper_content
        return prompt


def save_output(results_dir, agent_number, content):
    """Save agent output to results directory as markdown.

    Args:
        results_dir: Path to the results directory
        agent_number: Agent number (0-7)
        content: Content to save (string or dict)
    """
    results_dir.mkdir(parents=True, exist_ok=True)

    if agent_number == 7:
        filename = "final_synthesis.md"
    elif agent_number == 0:
        filename = "agent_00_orchestrator.md"
    else:
        filename = f"agent_{agent_number}_output.md"

    output_path = results_dir / filename

    with open(output_path, 'w', encoding='utf-8') as f:
        if isinstance(content, str):
            f.write(content)
        elif isinstance(content, dict):
            # Convert dict to markdown format
            agent_names = {
                1: "Methodology and Representation",
                2: "Prompt and Instruction Architecture",
                3: "Benchmark and Task-Ecology",
                4: "Safety, Bias, and Threat Model",
                5: "Reproducibility and Evidence Quality",
                6: "Conclusions, Claims, Interpretive Scope",
                0: "Orchestrator and Preprocessing"
            }
            agent_name = agent_names.get(agent_number, f"Agent {agent_number}")
            md = f"# Agent {agent_number}: {agent_name}\n\n"
            md += "## Analysis Output\n\n```json\n"
            md += json.dumps(content, indent=2, ensure_ascii=False)
            md += "\n```\n"
            f.write(md)
        else:
            f.write(str(content))

    return output_path


def print_status(message, status="INFO"):
    """Print colored status message."""
    colors = {
        "INFO": "\033[94m",    # Blue
        "SUCCESS": "\033[92m", # Green
        "ERROR": "\033[91m",   # Red
        "AGENT": "\033[95m"    # Magenta
    }
    reset = "\033[0m"
    print(f"{colors.get(status, '')}{message}{reset}")


def main(paper_path, model_name=None):
    """Main orchestration function.

    Args:
        paper_path: Path to the paper to analyze
        model_name: Optional model name (auto-detected if not provided)
    """
    print_status("=" * 80, "INFO")
    print_status("PAPER ANALYSIS ORCHESTRATOR", "INFO")
    print_status("=" * 80, "INFO")
    print()

    # Initialize WorkflowManager with model detection
    try:
        wm = WorkflowManager(paper_path, model_name)
    except FileNotFoundError as e:
        print_status(f"✗ Error initializing workflow: {e}", "ERROR")
        return 1

    # Read paper
    print_status(f"Reading paper: {paper_path}", "INFO")
    try:
        paper_content = wm.read_paper()
        print_status(f"✓ Paper loaded ({len(paper_content)} characters)", "SUCCESS")
    except Exception as e:
        print_status(f"✗ Error reading paper: {e}", "ERROR")
        return 1

    # Display analysis info
    print_status(f"Paper ID: {wm.paper_id}", "INFO")
    print_status(f"Model: {wm.model_name}", "INFO")
    print_status(f"Results will be saved to: results/{wm.paper_id}/", "INFO")
    print()

    # Store outputs from agents 1-6
    agent_outputs = []

    # Run agents 1-6
    for agent_num in range(1, 7):
        print_status(f"{'=' * 80}", "AGENT")
        print_status(f"LAUNCHING AGENT {agent_num}", "AGENT")
        print_status(f"{'=' * 80}", "AGENT")
        print()

        # Create prompt for this agent
        prompt = create_agent_task_prompt(agent_num, paper_content)

        # Display information
        agent_names = {
            1: "Methodology and Representation",
            2: "Prompt and Instruction Architecture",
            3: "Benchmark and Task-Ecology",
            4: "Safety, Bias, and Threat Model",
            5: "Reproducibility and Evidence Quality",
            6: "Conclusions, Claims, Interpretive Scope"
        }

        print_status(f"Agent {agent_num}: {agent_names[agent_num]}", "INFO")
        print_status(f"Prompt length: {len(prompt)} characters", "INFO")
        print()

        # Here we output the prompt for Claude Code to execute via Task tool
        print("AGENT_TASK_PROMPT_START")
        print(prompt)
        print("AGENT_TASK_PROMPT_END")
        print()

        # In actual execution, Claude Code would:
        # 1. See this prompt
        # 2. Use Task tool to launch a sub-agent
        # 3. Collect the output
        # 4. Return here to continue

        print_status("⚠ WAITING FOR AGENT OUTPUT", "INFO")
        print_status("(In actual execution, Claude Code would launch Task tool here)", "INFO")
        print()

        # Placeholder for output collection
        print("Enter 'AGENT_OUTPUT_START' on a line, paste output, then 'AGENT_OUTPUT_END':")
        print("(Or type 'MOCK' to use mock data for testing)")

        output_lines = []
        collecting = False

        for line in sys.stdin:
            line = line.rstrip('\n')

            if line == "MOCK":
                output_lines = [f'{{"agent_{agent_num}": "mock data"}}']
                break
            elif line == "AGENT_OUTPUT_START":
                collecting = True
            elif line == "AGENT_OUTPUT_END":
                break
            elif collecting:
                output_lines.append(line)

        agent_output = '\n'.join(output_lines)
        agent_outputs.append(agent_output)

        # Save output using WorkflowManager results directory
        output_path = save_output(wm.results_dir, agent_num, agent_output)
        print_status(f"✓ Agent {agent_num} output saved to: {output_path}", "SUCCESS")
        print()

    # Run agent 7 (synthesis)
    print_status(f"{'=' * 80}", "AGENT")
    print_status("LAUNCHING AGENT 7 - SYNTHESIS", "AGENT")
    print_status(f"{'=' * 80}", "AGENT")
    print()

    prompt = create_agent_task_prompt(7, paper_content, agent_outputs)
    print_status(f"Agent 7: Synthesis Orchestrator", "INFO")
    print_status(f"Prompt length: {len(prompt)} characters", "INFO")
    print()

    print("AGENT_TASK_PROMPT_START")
    print(prompt)
    print("AGENT_TASK_PROMPT_END")
    print()

    print_status("⚠ WAITING FOR FINAL SYNTHESIS", "INFO")
    print("Enter 'AGENT_OUTPUT_START' on a line, paste output, then 'AGENT_OUTPUT_END':")

    output_lines = []
    collecting = False

    for line in sys.stdin:
        line = line.rstrip('\n')

        if line == "MOCK":
            output_lines = [f'{{"synthesis": "mock synthesis"}}']
            break
        elif line == "AGENT_OUTPUT_START":
            collecting = True
        elif line == "AGENT_OUTPUT_END":
            break
        elif collecting:
            output_lines.append(line)

    synthesis_output = '\n'.join(output_lines)

    # Save synthesis using WorkflowManager results directory
    output_path = save_output(wm.results_dir, 7, synthesis_output)
    print_status(f"✓ Final synthesis saved to: {output_path}", "SUCCESS")
    print()

    # Summary
    print_status("=" * 80, "SUCCESS")
    print_status("ANALYSIS COMPLETE", "SUCCESS")
    print_status("=" * 80, "SUCCESS")
    print()
    print_status(f"Results saved in: results/{wm.paper_id}/", "SUCCESS")
    print_status(f"  Paper: {wm.paper_id}", "INFO")
    print_status(f"  Model: {wm.model_name}", "INFO")
    print_status(f"  Folder: {wm.results_dir.relative_to(wm.script_dir)}", "INFO")
    print()
    print_status("Output files:", "INFO")
    print_status(f"  ✓ final_synthesis.md - START HERE (technical analysis + public digests)", "SUCCESS")
    print_status(f"  ✓ agent_00_orchestrator.md - Orchestrator analysis", "INFO")
    print_status(f"  ✓ agent_1_output.md through agent_6_output.md - Individual analyses", "INFO")
    print()
    print_status("Public Digests:", "INFO")
    print_status(f"  📰 English version (in final_synthesis.md - PART 3)", "SUCCESS")
    print_status(f"  🇵🇱 Polish version (in final_synthesis.md - PART 3)", "SUCCESS")

    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <path-to-paper> [model-name]")
        print()
        print("Arguments:")
        print("  path-to-paper: Path to the paper file to analyze")
        print("  model-name:    Optional model name (e.g., Haiku, Sonnet, Opus)")
        print("                 If not provided, will auto-detect from environment")
        print()
        print("Examples:")
        print("  python orchestrator.py papers/my_paper.pdf")
        print("  python orchestrator.py papers/my_paper.pdf Haiku")
        sys.exit(1)

    paper_path = sys.argv[1]
    model_name = sys.argv[2] if len(sys.argv) > 2 else None
    sys.exit(main(paper_path, model_name))
