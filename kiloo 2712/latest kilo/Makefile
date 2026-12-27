bootstrap:
	npm install
gate:
	python scripts/local_gate.py --stage p01-scaffold
test:
	npm test && python -m pytest -q
audit-all:
	python scripts/local_gate.py --stage audit-all --auto-fix
