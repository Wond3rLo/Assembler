"""Тесты парсера и кодогенератора ассемблера УВМ."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from assembler import assemble_file
from encoder import encode_instruction
from parser import parse_program


class TestAssemblerStageTwo(unittest.TestCase):
    """Проверка генерации машинного кода из спецификации Варианта №27."""

    def test_spec_instructions_bytes(self) -> None:
        """Проверяет точное совпадение байтовых последовательностей тестов."""
        spec_path = Path(__file__).parent / "spec_test.uvm"
        instructions = parse_program(spec_path.read_text(encoding="utf-8"))
        encoded = [encode_instruction(ins) for ins in instructions]
        expected = [
            bytes([0x35, 0x09, 0x00, 0xAE, 0x02]),
            bytes([0xA1, 0x29, 0x00, 0x80, 0x04, 0xC0, 0x53]),
            bytes([0x1A, 0x01, 0x00, 0xEC, 0x01, 0x00]),
            bytes([0x30, 0x3B, 0x00, 0xD2, 0x05, 0x00]),
        ]
        self.assertEqual(encoded, expected)

    def test_cli_binary_output_and_test_mode(self) -> None:
        """Проверяет запись бинарного файла, вывод размера и режима -t."""
        spec_path = Path(__file__).parent / "spec_test.uvm"
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "out.bin"
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                raw = assemble_file(spec_path, out_path, test_mode=True)
            self.assertEqual(out_path.read_bytes(), raw)
            self.assertEqual(len(raw), 24)
            lines = buffer.getvalue().strip().splitlines()
            expected_lines = [
                "Размер двоичного файла: 24 байт",
                "0x35, 0x09, 0x00, 0xAE, 0x02",
                "0xA1, 0x29, 0x00, 0x80, 0x04, 0xC0, 0x53",
                "0x1A, 0x01, 0x00, 0xEC, 0x01, 0x00",
                "0x30, 0x3B, 0x00, 0xD2, 0x05, 0x00",
            ]
            self.assertEqual(lines, expected_lines)

    def test_invalid_syntax_raises(self) -> None:
        """Проверяет генерацию исключения при некорректной команде."""
        with self.assertRaises(SyntaxError):
            parse_program("unknown_op 1, 2")


if __name__ == "__main__":
    unittest.main()
