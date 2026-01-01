#!/usr/bin/env python3
"""
Tests for Paper Analysis System core functionality.
Run with: python -m pytest tests/ -v
Or: python tests/test_core.py
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import (
    load_env_file,
    load_config,
    validate_paper_content,
    PaperValidationError,
    AnalysisState,
    retry_with_backoff,
    RetryError,
    format_duration,
)
from workflow_manager import WorkflowManager


class TestLoadEnvFile(unittest.TestCase):
    """Tests for load_env_file function."""

    def test_load_env_file_basic(self):
        """Test loading a basic .env file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("TEST_VAR=test_value\n")
            f.write("ANOTHER_VAR=another_value\n")
            env_path = f.name

        try:
            # Clear any existing values
            os.environ.pop('TEST_VAR', None)
            os.environ.pop('ANOTHER_VAR', None)

            loaded = load_env_file(env_path)

            self.assertEqual(os.environ.get('TEST_VAR'), 'test_value')
            self.assertEqual(os.environ.get('ANOTHER_VAR'), 'another_value')
            self.assertIn('TEST_VAR', loaded)
        finally:
            os.unlink(env_path)
            os.environ.pop('TEST_VAR', None)
            os.environ.pop('ANOTHER_VAR', None)

    def test_load_env_file_with_comments(self):
        """Test that comments are ignored."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("# This is a comment\n")
            f.write("VALID_VAR=valid\n")
            f.write("# Another comment\n")
            env_path = f.name

        try:
            os.environ.pop('VALID_VAR', None)
            load_env_file(env_path)
            self.assertEqual(os.environ.get('VALID_VAR'), 'valid')
        finally:
            os.unlink(env_path)
            os.environ.pop('VALID_VAR', None)

    def test_load_env_file_no_override(self):
        """Test that existing env vars are not overridden."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("EXISTING_VAR=new_value\n")
            env_path = f.name

        try:
            os.environ['EXISTING_VAR'] = 'original_value'
            load_env_file(env_path)
            self.assertEqual(os.environ.get('EXISTING_VAR'), 'original_value')
        finally:
            os.unlink(env_path)
            os.environ.pop('EXISTING_VAR', None)

    def test_load_env_file_with_quotes(self):
        """Test that quoted values are handled correctly."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write('QUOTED_VAR="quoted value"\n')
            f.write("SINGLE_QUOTED='single quoted'\n")
            env_path = f.name

        try:
            os.environ.pop('QUOTED_VAR', None)
            os.environ.pop('SINGLE_QUOTED', None)
            load_env_file(env_path)
            self.assertEqual(os.environ.get('QUOTED_VAR'), 'quoted value')
            self.assertEqual(os.environ.get('SINGLE_QUOTED'), 'single quoted')
        finally:
            os.unlink(env_path)
            os.environ.pop('QUOTED_VAR', None)
            os.environ.pop('SINGLE_QUOTED', None)


class TestLoadConfig(unittest.TestCase):
    """Tests for load_config function."""

    def test_load_config_defaults(self):
        """Test that defaults are returned when no config file exists."""
        config = load_config("/nonexistent/config.yaml")

        self.assertIn('temperature', config)
        self.assertIn('max_tokens', config)
        self.assertIn('retry', config)
        self.assertEqual(config['temperature'], 0.7)

    def test_load_config_json(self):
        """Test loading JSON config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            json.dump({'temperature': 0.5}, f)
            config_path = f.name

        try:
            config = load_config(config_path)
            self.assertEqual(config['temperature'], 0.5)
        finally:
            os.unlink(config_path)


class TestValidatePaperContent(unittest.TestCase):
    """Tests for validate_paper_content function."""

    def test_validate_valid_content(self):
        """Test validation of valid paper content."""
        content = "This is a valid paper content. " * 100
        result = validate_paper_content(content)

        self.assertIn('valid', result)
        self.assertIn('stats', result)
        self.assertGreater(result['stats']['words'], 200)

    def test_validate_empty_content(self):
        """Test validation fails for empty content."""
        with self.assertRaises(PaperValidationError):
            validate_paper_content("")

    def test_validate_too_short(self):
        """Test validation fails for too-short content."""
        with self.assertRaises(PaperValidationError):
            validate_paper_content("Too short", min_length=1000)

    def test_validate_too_few_words(self):
        """Test validation fails for too few words."""
        content = "word " * 50  # Only 50 words
        with self.assertRaises(PaperValidationError):
            validate_paper_content(content, min_words=200)

    def test_validate_high_garbage_ratio(self):
        """Test warning for high garbage ratio."""
        content = "Text! @#$%^&*()_+{}|:<>? " * 100
        result = validate_paper_content(content, max_garbage_ratio=0.5)

        # Should have warnings but not fail
        self.assertIn('warnings', result)


class TestAnalysisState(unittest.TestCase):
    """Tests for AnalysisState class."""

    def setUp(self):
        """Create temp directory for state files."""
        self.temp_dir = tempfile.mkdtemp()
        self.results_dir = Path(self.temp_dir) / "results"
        self.results_dir.mkdir()

    def tearDown(self):
        """Clean up temp directory."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_state_initialization(self):
        """Test state initializes correctly."""
        state = AnalysisState(self.results_dir)

        self.assertEqual(state.state['status'], 'not_started')
        self.assertEqual(state.state['completed_agents'], [])

    def test_state_start_analysis(self):
        """Test marking analysis as started."""
        state = AnalysisState(self.results_dir)
        state.start_analysis("test_paper.pdf", "claude-sonnet")

        self.assertEqual(state.state['status'], 'in_progress')
        self.assertEqual(state.state['paper_path'], "test_paper.pdf")
        self.assertEqual(state.state['model_id'], "claude-sonnet")

    def test_state_mark_agent_complete(self):
        """Test marking agent as complete."""
        state = AnalysisState(self.results_dir)
        state.start_analysis("test.pdf", "claude")
        state.mark_agent_complete(1, "agent_1_output.md", 10.5)

        self.assertIn(1, state.get_completed_agents())

    def test_state_resume(self):
        """Test resume capability."""
        state = AnalysisState(self.results_dir)
        state.start_analysis("test.pdf", "claude")
        state.mark_agent_complete(1, "agent_1_output.md", 10.0)
        state.mark_agent_complete(2, "agent_2_output.md", 15.0)

        # Create new state instance (simulating restart)
        state2 = AnalysisState(self.results_dir)

        self.assertTrue(state2.can_resume())
        resume_info = state2.get_resume_info()
        self.assertEqual(resume_info['completed_agents'], [1, 2])
        self.assertEqual(resume_info['next_agent'], 3)

    def test_state_cleanup(self):
        """Test state file cleanup."""
        state = AnalysisState(self.results_dir)
        state.start_analysis("test.pdf", "claude")
        state.mark_complete()
        state.cleanup()

        self.assertFalse(state.state_file.exists())


class TestRetryDecorator(unittest.TestCase):
    """Tests for retry_with_backoff decorator."""

    def test_retry_success_first_try(self):
        """Test function that succeeds on first try."""
        call_count = 0

        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def always_succeeds():
            nonlocal call_count
            call_count += 1
            return "success"

        result = always_succeeds()
        self.assertEqual(result, "success")
        self.assertEqual(call_count, 1)

    def test_retry_eventual_success(self):
        """Test function that fails then succeeds."""
        call_count = 0

        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def fails_twice():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise TimeoutError("Temporary failure")
            return "success"

        result = fails_twice()
        self.assertEqual(result, "success")
        self.assertEqual(call_count, 3)

    def test_retry_all_fail(self):
        """Test function that always fails."""
        call_count = 0

        @retry_with_backoff(max_retries=2, base_delay=0.01)
        def always_fails():
            nonlocal call_count
            call_count += 1
            raise TimeoutError("Always fails")

        with self.assertRaises(RetryError) as context:
            always_fails()

        self.assertEqual(call_count, 3)  # Initial + 2 retries
        self.assertEqual(context.exception.attempts, 3)


class TestWorkflowManager(unittest.TestCase):
    """Tests for WorkflowManager class."""

    def setUp(self):
        """Create temp files for testing."""
        self.temp_dir = tempfile.mkdtemp()

        # Create a test text file
        self.test_file = Path(self.temp_dir) / "test_paper.txt"
        with open(self.test_file, 'w') as f:
            f.write("This is test paper content. " * 100)

    def tearDown(self):
        """Clean up temp files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_workflow_manager_init(self):
        """Test WorkflowManager initialization."""
        wm = WorkflowManager(self.test_file, model_name="TestModel")

        self.assertEqual(wm.paper_path, self.test_file)
        self.assertEqual(wm.model_name, "TestModel")
        self.assertIn("TestModel", wm.paper_id)

    def test_workflow_manager_file_not_found(self):
        """Test WorkflowManager with non-existent file."""
        with self.assertRaises(FileNotFoundError):
            WorkflowManager("/nonexistent/paper.pdf")

    def test_workflow_manager_read_text(self):
        """Test reading text file."""
        wm = WorkflowManager(self.test_file)
        content = wm.read_paper()

        self.assertIn("test paper content", content)

    def test_workflow_manager_save_output(self):
        """Test saving agent output."""
        wm = WorkflowManager(self.test_file)
        output_path = wm.save_agent_output(1, "Test output content")

        self.assertTrue(Path(output_path).exists())
        with open(output_path) as f:
            self.assertEqual(f.read(), "Test output content")

    def test_workflow_manager_paper_id_format(self):
        """Test paper ID format."""
        wm = WorkflowManager(self.test_file, model_name="Sonnet")

        # Should contain paper name, date, and model
        self.assertIn("test_paper", wm.paper_id)
        self.assertIn("Sonnet", wm.paper_id)


class TestFormatDuration(unittest.TestCase):
    """Tests for format_duration function."""

    def test_format_seconds(self):
        """Test formatting seconds."""
        self.assertEqual(format_duration(30), "30.0s")
        self.assertEqual(format_duration(5.5), "5.5s")

    def test_format_minutes(self):
        """Test formatting minutes."""
        self.assertEqual(format_duration(90), "1m 30s")
        self.assertEqual(format_duration(300), "5m 0s")

    def test_format_hours(self):
        """Test formatting hours."""
        self.assertEqual(format_duration(3700), "1h 1m")


class TestOrchestratorParsing(unittest.TestCase):
    """Tests for orchestrator output parsing."""

    def test_parse_llm_eval_type(self):
        """Test parsing LLM_EVAL paper type."""
        # Import here to avoid circular imports
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from orchestrator import parse_orchestrator_output

        output = '''
        {
            "paper_type": "LLM_EVAL",
            "orchestration_metadata": {
                "paper_type": "LLM_EVAL",
                "type_confidence": "high",
                "routing_decisions": {
                    "agent_2_prompts": "ALWAYS"
                }
            }
        }
        '''

        result = parse_orchestrator_output(output)
        self.assertEqual(result['paper_type'], 'LLM_EVAL')
        self.assertTrue(result['routing_decisions']['agent_2'])

    def test_parse_cv_type(self):
        """Test parsing COMPUTER_VISION paper type."""
        from orchestrator import parse_orchestrator_output

        output = "Paper type detected: COMPUTER_VISION"

        result = parse_orchestrator_output(output)
        self.assertEqual(result['paper_type'], 'COMPUTER_VISION')
        self.assertFalse(result['routing_decisions']['agent_2'])


class TestIntegration(unittest.TestCase):
    """Integration tests for the paper analysis system."""

    def test_full_workflow_text_file(self):
        """Test complete workflow with text file (no API calls)."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test paper
            paper_path = Path(temp_dir) / "test_paper.txt"
            with open(paper_path, 'w') as f:
                f.write("This is a comprehensive test paper about machine learning. " * 200)

            # Initialize workflow
            wm = WorkflowManager(paper_path, model_name="TestModel")

            # Read paper
            content = wm.read_paper()
            self.assertGreater(len(content), 1000)

            # Validate content
            validation = validate_paper_content(content)
            self.assertTrue(validation['valid'] or not validation['warnings'])

            # Save mock agent output
            for agent_num in range(1, 7):
                wm.save_agent_output(agent_num, f"Mock output for agent {agent_num}")

            # Check all outputs saved
            self.assertEqual(len(wm.agent_outputs), 6)

            # Load existing outputs
            loaded = wm.load_existing_outputs()
            self.assertEqual(len(loaded), 6)


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestLoadEnvFile))
    suite.addTests(loader.loadTestsFromTestCase(TestLoadConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestValidatePaperContent))
    suite.addTests(loader.loadTestsFromTestCase(TestAnalysisState))
    suite.addTests(loader.loadTestsFromTestCase(TestRetryDecorator))
    suite.addTests(loader.loadTestsFromTestCase(TestWorkflowManager))
    suite.addTests(loader.loadTestsFromTestCase(TestFormatDuration))
    suite.addTests(loader.loadTestsFromTestCase(TestOrchestratorParsing))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
