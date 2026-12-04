"""Интерпретатор учебной виртуальной машины (Вариант №27)."""

import argparse
import json
from pathlib import Path
from decoder import MASK_OPCODE, decode_instruction, get_instruction_size
from parser import (
    Instruction,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
)

DEFAULT_MEMORY_SIZE = 4096
INITIAL_CELL_VALUE = 0
INITIAL_PC = 0
RANGE_PARTS_COUNT = 2


class VirtualMachine:
    """Модель УВМ с объединённой памятью команд и данных."""

    def __init__(self, memory_size: int = DEFAULT_MEMORY_SIZE) -> None:
        """Инициализирует объединённую память УВМ нулями."""
        self.memory: list[int] = [INITIAL_CELL_VALUE] * memory_size
        self.code_end: int = INITIAL_PC

    def load_program(self, machine_code: bytes) -> None:
        """Загружает байты программы в начало объединённой памяти."""
        if len(machine_code) > len(self.memory):
            raise MemoryError("Размер программы превышает объём памяти УВМ")
        for idx, byte in enumerate(machine_code):
            self.memory[idx] = byte
        self.code_end = len(machine_code)

    def _read_cell(self, address: int) -> int:
        """Читает значение из ячейки памяти с проверкой границ."""
        if address < INITIAL_PC or address >= len(self.memory):
            raise IndexError(f"Выход за границы памяти при чтении: {address}")
        return self.memory[address]

    def _write_cell(self, address: int, value: int) -> None:
        """Записывает значение в ячейку памяти с проверкой границ."""
        if address < INITIAL_PC or address >= len(self.memory):
            raise IndexError(f"Выход за границы памяти при записи: {address}")
        self.memory[address] = value

    def execute_instruction(self, instr: Instruction) -> None:
        """Выполняет одну декодированную команду УВМ."""
        fields = instr.fields
        if instr.opcode == OP_LOAD_CONST:
            self._write_cell(fields["B"], fields["C"])
            return
        if instr.opcode == OP_READ_MEM:
            base_addr = self._read_cell(fields["C"])
            value = self._read_cell(base_addr + fields["D"])
            self._write_cell(fields["B"], value)
            return
        if instr.opcode == OP_WRITE_MEM:
            target_addr = self._read_cell(fields["C"])
            value = self._read_cell(fields["B"])
            self._write_cell(target_addr, value)
            return
        raise NotImplementedError(f"Операция {instr.opcode} не реализована")

    def run(self) -> None:
        """Выполняет основной цикл интерпретации из объединённой памяти."""
        pc = INITIAL_PC
        while pc < self.code_end:
            opcode = self._read_cell(pc) & MASK_OPCODE
            size = get_instruction_size(opcode)
            if pc + size > self.code_end:
                raise ValueError("Неполная команда в конце секции кода")
            raw = bytes(self.memory[pc : pc + size])
            instr = decode_instruction(raw)
            self.execute_instruction(instr)
            pc += size

    def dump_range(self, start: int, end: int) -> dict[str, int]:
        """Формирует словарь значений памяти для заданного диапазона."""
        if start < INITIAL_PC or end >= len(self.memory) or start > end:
            raise ValueError(f"Некорректный диапазон дампа: {start}:{end}")
        return {
            str(addr): self.memory[addr] for addr in range(start, end + 1)
        }


def parse_dump_range(range_text: str) -> tuple[int, int]:
    """Разбирает строку диапазона вида start:end в пару целых чисел."""
    parts = range_text.split(":")
    if len(parts) != RANGE_PARTS_COUNT:
        raise ValueError("Диапазон памяти должен иметь формат start:end")
    return int(parts[0]), int(parts[1])


def build_arg_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки для интерпретатора."""
    cli = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (Вариант 27)"
    )
    cli.add_argument(
        "-i", "--input", required=True, help="Путь к бинарному файлу (.bin)"
    )
    cli.add_argument(
        "-o", "--output", required=True, help="Путь к JSON-файлу дампа памяти"
    )
    cli.add_argument(
        "-r",
        "--range",
        required=True,
        help="Диапазон адресов для дампа в формате start:end",
    )
    return cli


def run_interpreter(
    binary_path: Path, dump_path: Path, range_text: str
) -> dict[str, int]:
    """Запускает программу на УВМ и сохраняет дамп памяти в JSON."""
    start, end = parse_dump_range(range_text)
    vm = VirtualMachine()
    vm.load_program(binary_path.read_bytes())
    vm.run()
    dump_data = vm.dump_range(start, end)
    dump_path.write_text(
        json.dumps(dump_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return dump_data


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения интерпретатора."""
    args = build_arg_parser().parse_args(argv)
    run_interpreter(Path(args.input), Path(args.output), args.range)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
