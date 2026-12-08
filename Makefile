.PHONY: install run debug clean lint package

MAZE_WHEEL := ./mazegenerator-2.1.0-py3-none-any.whl

install:
	python3 -m pip install -r requirements.txt
	python3 -m pip install "$(MAZE_WHEEL)"

run:
	python3 pac-man.py config.json

debug:
	python3 -m pdb pac-man.py config.json

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs


package:
	python3 -m venv venv
	venv/bin/python -m pip install --upgrade pip
	venv/bin/python -m pip install -r requirements.txt
	venv/bin/python -m pip install "$(MAZE_WHEEL)"
	venv/bin/python -m pip install pyinstaller
	bash packaging/build.sh