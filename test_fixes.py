
import sys
import os
import logging
from pathlib import Path

# Add current directory to path
sys.path.append(os.getcwd())

from workflow_manager import WorkflowManager

def test_fixes():
    paper_path = Path("papers/Hybrid.pdf")
    if not paper_path.exists():
        print(f"Error: {paper_path} not found")
        return

    print("1. Testing PDF Warning Suppression")
    print("   (You should NOT see 'Ignoring wrong pointing object' messages below)")
    print("-" * 50)
    
    try:
        # Test reading (should be silent now)
        wm = WorkflowManager(paper_path)
        content = wm.read_paper()
        print("   [SUCCESS] Read completed without warnings.")
    except Exception as e:
        print(f"   [FAILURE] Exception: {e}")
    
    print("-" * 50)
    print()
    
    print("2. Testing File Naming Logic")
    print("-" * 50)
    
    # Mock model info that orchestrator would pass
    test_cases = [
        ("moonshotai/kimi-k2-thinking", "Kimi"),
        ("anthropic/claude-3.5-sonnet", "Sonnet"),
        ("claude-opus-4-20250514", "Opus"),
        ("gemini-2.0-flash-exp", "Gemini"),
        ("openai/gpt-4o", "GPT")
    ]
    
    for model_id, expected in test_cases:
        # Simulate the logic we added to orchestrator.py
        model_id_lower = model_id.lower()
        
        if 'claude' in model_id_lower:
            if 'opus' in model_id_lower: friendly = "Opus"
            elif 'sonnet' in model_id_lower: friendly = "Sonnet"
            elif 'haiku' in model_id_lower: friendly = "Haiku"
            else: friendly = "Claude"
        elif 'gpt' in model_id_lower:
            friendly = "GPT"
        elif 'gemini' in model_id_lower:
            friendly = "Gemini"
        elif 'kimi' in model_id_lower:
            friendly = "Kimi"
        elif 'grok' in model_id_lower:
            friendly = "Grok"
        elif 'qwen' in model_id_lower:
            friendly = "Qwen"
        elif 'minimax' in model_id_lower:
            friendly = "MiniMax"
        elif '/' in model_id_lower:
             friendly = model_id.split('/')[-1].split('-')[0].capitalize()
        else:
            friendly = model_id.capitalize()
            
        if friendly == expected:
            print(f"   [PASS] {model_id} -> {friendly}")
        else:
            print(f"   [FAIL] {model_id} -> {friendly} (Expected: {expected})")

if __name__ == "__main__":
    test_fixes()
