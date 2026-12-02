PYTHON = python3

.PHONY: test run clean

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

run:
	PYTHONPATH=src $(PYTHON) -m assembler -i tests/spec_test.uvm -o out.bin -t

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache *.bin
