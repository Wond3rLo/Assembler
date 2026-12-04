"""Тесты интерпретатора и операций с объединённой памятью УВМ."""

import json
from pathlib import Path
import tempfile
import unittest

from assembler import assemble_file
from decoder import decode_instruction
from encoder import encode_instruction
from interpreter import run_interpreter
from parser import parse_program


class TestInterpreterStageThree(unittest.TestCase):
    """Проверка декодирования, модели памяти и базовых команд УВМ."""

    def test_decode_roundtrip(self) -> None:
        """Проверяет обратное декодирование всех команд из спецификации."""
        spec_path = Path(__file__).parent / "spec_test.uvm"
        instructions = parse_program(spec_path.read_text(encoding="utf-8"))
        for instr in instructions:
            raw = encode_instruction(instr)
            self.assertEqual(decode_instruction(raw), instr)

    def test_copy_array_program_and_json_dump(self) -> None:
        """Проверяет копирование массива и сохранение дампа памяти в JSON."""
        prog_path = Path(__file__).parent / "copy_array.uvm"
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "copy.bin"
            dump_path = Path(tmp_dir) / "dump.json"
            assemble_file(prog_path, bin_path, test_mode=False)
            result = run_interpreter(bin_path, dump_path, "100:113")
            saved = json.loads(dump_path.read_text(encoding="utf-8"))
            self.assertEqual(result, saved)
            self.assertEqual(saved["110"], 11)
            self.assertEqual(saved["111"], 22)
            self.assertEqual(saved["112"], 33)
            self.assertEqual(saved["113"], 44)


if __name__ == "__main__":
    unittest.main()
