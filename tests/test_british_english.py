"""Tests for the conservative British spelling review."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_british_english import Finding, findings

class BritishEnglishTests(unittest.TestCase):
    def test_prose_and_capitals(self):
        self.assertEqual(list(findings("Labeled behavior and tokenization.")), [
            Finding(1, 1, "Labeled", "Labelled"),
            Finding(1, 9, "behavior", "behaviour"),
            Finding(1, 22, "tokenization", "tokenisation"),
        ])

    def test_code_and_identifiers(self):
        md = """Use `tokenizer` and `authorization` in code; optimize the model.
```python
authorization = "color"
```
~~~json
{"color": "black"}
~~~
    normalize_model()
The config customize_theme calls a reader."""
        self.assertEqual([(x.line, x.word) for x in findings(md)], [(1, "optimize")])

    def test_urls_link_titles_quotes_and_email(self):
        source = """[Center for AI Research](https://example.org/behavior).
"https://example.org/color" and see https://example.org/quantization.
The paper says “optimize every model” but we optimize nothing.
> This is an organization name from a quoted source.
Contact center@example.org; the center of the room.
The text says 'behavior', not behavior."""
        self.assertEqual([(x.line, x.word) for x in findings(source)], [(3, "optimize"), (5, "center"), (6, "behavior")])

    def test_ambiguous_terms_and_british_spelling(self):
        self.assertEqual(list(findings("A licence may license a program. Practice makes perfect. Customise the tokeniser; labelled and quantisation.")), [])

    def test_noun_license(self):
        self.assertEqual([(x.word, x.suggestion) for x in findings("Check the license. A vendor may license an app. Check their licenses.")], [
            ("license", "licence"), ("licenses", "licences"),
        ])

    def test_comment_and_reference(self):
        source = """<!-- color
normalization -->
[ref]: https://example.com/color
Normalizing loss."""
        self.assertEqual([(x.line, x.word) for x in findings(source)], [(4, "Normalizing")])

    def test_report_only_and_strict(self):
        script = Path(__file__).resolve().parents[1] / "scripts/check_british_english.py"
        with tempfile.TemporaryDirectory() as directory:
            guide = Path(directory) / "guides/sample/README.md"
            guide.parent.mkdir(parents=True)
            guide.write_text("The model's behavior is fine.", encoding="utf-8")
            command = [sys.executable, str(script), "--root", directory]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn("behavior → behaviour", result.stdout)
            self.assertEqual(subprocess.run(command + ["--strict"], capture_output=True).returncode, 1)
            guide.write_text("The model's behaviour is fine.", encoding="utf-8")
            self.assertEqual(subprocess.run(command + ["--strict"], capture_output=True).returncode, 0)

if __name__ == "__main__":
    unittest.main()
