PYTHON = python3

.PHONY: test run-asm run-vm clean

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

run-asm:
	PYTHONPATH=src $(PYTHON) -m assembler -i tests/copy_array.uvm -o out.bin -t

run-vm:
	PYTHONPATH=src $(PYTHON) -m interpreter -i out.bin -o dump.json -r 100:115

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache *.bin *.json
