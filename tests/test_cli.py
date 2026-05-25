import os
import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from click.testing import CliRunner
from cli import init, add, list_tasks


@pytest.fixture
def runner():
    return CliRunner()


def test_init_database(runner):
    with runner.isolated_filesystem():
        # 1. Create a fresh engine inside the isolated temp folder
        test_engine = create_engine("sqlite:///tasks.db")

        # 2. Patch the CLI so it uses our test engine instead of the real one
        with patch('cli.engine', test_engine):
            result = runner.invoke(init)

            # 3. Assertions
            assert result.exit_code == 0
            assert "Database initialized successfully" in result.output
            assert os.path.exists('tasks.db')  # This will now correctly return True!


def test_add_and_list_task(runner):
    with runner.isolated_filesystem():
        # Create a fresh engine and patch the session factory for testing CRUD
        test_engine = create_engine("sqlite:///tasks.db")

        with patch('cli.engine', test_engine), patch('cli.get_session') as mock_get_session:
            # We must also ensure get_session yields a session tied to the test engine
            from sqlalchemy.orm import sessionmaker
            TestSessionLocal = sessionmaker(bind=test_engine)
            mock_get_session.return_value = TestSessionLocal()

            # 1. Initialize DB
            runner.invoke(init)

            # 2. Add Task
            add_result = runner.invoke(add, ['Master CI/CD', '-d', 'Prepare for Month 2'])
            assert add_result.exit_code == 0
            assert "Success!" in add_result.output

            # 3. List Task
            list_result = runner.invoke(list_tasks)
            assert list_result.exit_code == 0
            assert "Master CI/CD" in list_result.output