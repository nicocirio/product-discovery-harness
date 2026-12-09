.PHONY: test validate

test:
	python3 -m pytest

validate:
	PYTHONPATH=src python3 -m pytest tests/test_memory.py tests/test_setup.py tests/test_where.py
