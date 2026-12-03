"""CLI-приложение ассемблера УВМ: трансляция в машинный код."""

import argparse
from pathlib import Path
from encoder import encode_instruction, encode_program
from parser import Instruction, parse_program


def format_bytes(instructions: list[Instruction]) -> str:
    """Форматирует машинный код команд в виде шестнадцатеричных байтов."""
    lines: list[str] = []
    for instr in instructions:
        raw = encode_instruction(instr)
        hex_items = [f"0x{byte:02X}" for byte in raw]
        lines.append(", ".join(hex_items))
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки для ассемблера."""
    cli = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (Вариант 27)"
    )
    cli.add_argument(
        "-i", "--input", required=True, help="Путь к исходному файлу (.uvm)"
    )
    cli.add_argument(
        "-o", "--output", required=True, help="Путь к выходному бинарному файлу"
    )
    cli.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Режим тестирования: вывод байтового представления",
    )
    return cli


def assemble_file(
    input_path: Path, output_path: Path, test_mode: bool
) -> bytes:
    """Ассемблирует исходный файл, сохраняет бинарник и выводит статистику."""
    source_text = input_path.read_text(encoding="utf-8")
    instructions = parse_program(source_text)
    machine_code = encode_program(instructions)
    output_path.write_bytes(machine_code)
    print(f"Размер двоичного файла: {len(machine_code)} байт")
    if test_mode:
        print(format_bytes(instructions))
    return machine_code


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения ассемблера."""
    args = build_arg_parser().parse_args(argv)
    assemble_file(Path(args.input), Path(args.output), args.test)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
