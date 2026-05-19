from prompt_harness.renderers.mermaid_renderer import MermaidRenderer
from prompt_harness.validators.mermaid_validator import MermaidValidator


def test_mermaid_flowchart_is_valid():
    code = MermaidRenderer().render("flowchart", "テスト")
    assert MermaidValidator().validate(code) == []
    assert code.startswith("flowchart")
