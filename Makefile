.PHONY: install install-gui test sample sample-url-prompt sample-url-prompt-all gui clean

install:
	pip install -e .[dev]

install-gui:
	pip install -e .[dev,gui]

test:
	pytest

sample:
	prompt-harness report --input examples/sample_research.yaml --profile deep_research --output outputs/reports/sample_report.html
	prompt-harness build-prompt --topic "AI開発トレンドを調査して図解付きで説明する" --profile deep_research --output outputs/prompts/deep_research_prompt.md
	prompt-harness diagram --diagram-type flowchart --topic "調査から帳票出力まで" --output outputs/diagrams/research_flow.mmd

sample-url-prompt:
	prompt-harness url-prompt https://github.com/soxoj/maigret https://github.com/tirth8205/code-review-graph --model openai_gpt_5_5_thinking --model claude --model gemini --output-dir outputs/prompts/url_prompt_package --bundle-name url_prompt_package

sample-url-prompt-all:
	prompt-harness url-prompt https://github.com/soxoj/maigret https://github.com/tirth8205/code-review-graph --model openai_gpt_5_5_thinking --model openai_gpt_5_4_thinking --model claude --model gemini --model grok --model qwen --output-dir outputs/prompts/url_prompt_package_all --bundle-name url_prompt_package_all

gui:
	streamlit run app/streamlit_app.py

clean:
	rm -rf outputs/reports/*.html outputs/prompts/*.md outputs/prompts/url_prompt_package* outputs/diagrams/*.mmd .pytest_cache
