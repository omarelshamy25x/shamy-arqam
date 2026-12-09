import doctest
import re
from pathlib import Path


def test_readme_python_examples():
    readme = Path(__file__).resolve().parents[1] / "README.md"
    text = readme.read_text(encoding="utf-8")
    blocks = re.finditer(r"^```python\n(.*?)^```[ \t]*$", text, re.M | re.S)
    parser = doctest.DocTestParser()
    runner = doctest.DocTestRunner()
    for match in blocks:
        line = text.count("\n", 0, match.start(1))
        transcript = parser.get_doctest(match[1], {}, readme.name, str(readme), line)
        if transcript.examples:
            runner.run(transcript)
    result = runner.summarize()
    assert result.attempted > 0, "README has no Python transcript examples"
    assert result.failed == 0
