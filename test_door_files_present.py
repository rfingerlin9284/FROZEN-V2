import os
import pytest

ROOT = os.path.dirname(os.path.abspath(__file__))

DOOR_FILES = [
    os.path.join(ROOT, 'run_autonomous.py'),
    os.path.join(ROOT, 'tools', 'safe_start_paper_trading.sh'),
    os.path.join(ROOT, 'tools', 'start_paper_with_ibkr.sh'),
    os.path.join(ROOT, 'foundation', 'rick_charter.py'),
]


def test_door_files_exist():
    missing = [f for f in DOOR_FILES if not os.path.exists(f)]
    assert not missing, f"Missing door files: {missing}"


def test_run_autonomous_readable():
    path = os.path.join(ROOT, 'run_autonomous.py')
    assert os.access(path, os.R_OK), 'run_autonomous.py must be readable'
