
import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.append(os.getcwd())

from workflow_manager import WorkflowManager

def test_pymupdf():
    paper_path = Path("papers/Hybrid.pdf")
    if not paper_path.exists():
        print(f"Error: {paper_path} not found")
        return

    print("Testing PyMuPDF Integration")
    print("-" * 50)
    
    try:
        wm = WorkflowManager(paper_path)
        content = wm.read_paper()
        
        if len(content) > 100:
            print(f"   [SUCCESS] Successfully read PDF. Content length: {len(content)} chars")
            print(f"   [PREVIEW] {content[:200]}...")
        else:
            print("   [FAILURE] Read content is too short or empty.")
            
    except ImportError as e:
        print(f"   [FAILURE] ImportError: {e}")
    except Exception as e:
        print(f"   [FAILURE] Exception: {e}")
    
    print("-" * 50)

if __name__ == "__main__":
    test_pymupdf()
