.PHONY: test test-ui test-all run lint schema sim-schema llm-smoke

test:
	uv run pytest -m "not ui and not slow and not llm" -q

test-ui:
	uv run pytest -m ui -q

test-all:
	uv run pytest -m "not llm" -q

run:
	uv run uvicorn besluitstudio.api.app:app --reload

lint:
	uv run ruff check .

schema:
	uv run python -m besluitstudio.profile.loader

sim-schema:
	uv run python -c "import json; from besluitstudio.sim.contract import SimResult, SimInput; json.dump({'SimResult': SimResult.model_json_schema(), 'SimInput': SimInput.model_json_schema()}, open('sim.schema.json', 'w'), indent=2, ensure_ascii=False)"

llm-smoke:
	BESLUITSTUDIO_LLM=$(PROVIDER) uv run --extra llm python -m besluitstudio.llm.smoke
