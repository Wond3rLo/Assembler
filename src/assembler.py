"""CLI-приложение ассемблера УВМ: трансляция в промежуточное представление."""

import argparse
from pathlib import Path
from parser import Instruction, parse_program


def format_ir(instructions: list[Instruction]) -> str:
    """Форматирует промежуточное представление в виде полей и значений."""
    lines: list[str] = []
    for instr in instructions:
        pairs = [f"{key}={val}" for key, val in instr.fields.items()]
        lines.append(f"({', '.join(pairs)})")
    return "
".join(lines)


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
        help="Режим тестирования: вывод промежуточного представления",
    )
    return cli


def assemble_file(input_path: Path, test_mode: bool) -> list[Instruction]:
    """Читает исходный код, транслирует в IR и выводит результат в тесте."""
    source_text = input_path.read_text(encoding="utf-8")
    instructions = parse_program(source_text)
    if test_mode:
        print(format_ir(instructions))
    return instructions


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения ассемблера."""
    args = build_arg_parser().parse_args(argv)
    input_path = Path(args.input)
    assemble_file(input_path, args.test)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
