"""Run each advertised Python example in its own namespace."""
import re
from pathlib import Path

import pytest

README = Path(__file__).resolve().parents[1] / "README.md"
BLOCKS = re.findall(r"^```python\n(.*?)^```", README.read_text(encoding="utf-8"), re.M | re.S)


@pytest.mark.parametrize("snippet", BLOCKS, ids=[f"example-{i+1}" for i in range(len(BLOCKS))])
def test_readme_example(snippet):
    exec(compile(snippet, str(README), "exec"), {})
