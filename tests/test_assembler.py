"""Тесты парсера и промежуточного представления ассемблера УВМ."""

import io
from contextlib import redirect_stdout
from pathlib import Path
import unittest

from assembler import assemble_file
from parser import parse_program


class TestAssemblerStageOne(unittest.TestCase):
    """Проверка трансляции тестовых команд из спецификации Варианта №27."""

    def test_spec_instructions_ir(self) -> None:
        """Проверяет соответствие полей и значений спецификации УВМ."""
        spec_path = Path(__file__).parent / "spec_test.uvm"
        instructions = parse_program(spec_path.read_text(encoding="utf-8"))
        expected = [
            {"A": 5, "B": 147, "C": 343},
            {"A": 1, "B": 666, "C": 576, "D": 335},
            {"A": 10, "B": 17, "C": 246},
            {"A": 0, "B": 947, "C": 745},
        ]
        self.assertEqual([ins.fields for ins in instructions], expected)

    def test_cli_test_mode_output(self) -> None:
        """Проверяет вывод промежуточного представления в режиме -t."""
        spec_path = Path(__file__).parent / "spec_test.uvm"
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            assemble_file(spec_path, test_mode=True)
        expected_lines = [
            "(A=5, B=147, C=343)",
            "(A=1, B=666, C=576, D=335)",
            "(A=10, B=17, C=246)",
            "(A=0, B=947, C=745)",
        ]
        self.assertEqual(buffer.getvalue().strip().splitlines(), expected_lines)

    def test_invalid_syntax_raises(self) -> None:
        """Проверяет генерацию исключения при некорректной команде."""
        with self.assertRaises(SyntaxError):
            parse_program("unknown_op 1, 2")


if __name__ == "__main__":
    unittest.main()
