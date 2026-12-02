"""Модуль разбора алгебраического языка ассемблера УВМ в промежуточное
представление."""

from dataclasses import dataclass
import re

OP_LOAD_CONST = 5
OP_READ_MEM = 1
OP_WRITE_MEM = 10
OP_SGN = 0

MAX_ADDR = (1 << 21) - 1
MAX_CONST = (1 << 15) - 1
MAX_OFFSET = (1 << 10) - 1
MIN_FIELD_VAL = 0

COMMENT_PREFIX = ";"

RE_LOAD_CONST = re.compile(r"^mem\[(\d+)\]\s*=\s*(\d+)$")
RE_READ_MEM = re.compile(
    r"^mem\[(\d+)\]\s*=\s*mem\[mem\[(\d+)\]\s*\+\s*(\d+)\]$"
)
RE_WRITE_MEM = re.compile(r"^mem\[mem\[(\d+)\]\s*\]\s*=\s*mem\[(\d+)\]$")
RE_SGN = re.compile(
    r"^mem\[mem\[(\d+)\]\s*\]\s*=\s*sgn\(\s*mem\[(\d+)\]\s*\)$"
)


@dataclass(frozen=True)
class Instruction:
    """Промежуточное представление одной команды УВМ."""

    opcode: int
    fields: dict[str, int]


def validate_range(name: str, value: int, max_val: int) -> None:
    """Проверяет попадание значения поля в допустимый битовый диапазон."""
    if value < MIN_FIELD_VAL or value > max_val:
        raise ValueError(
            f"Поле {name}={value} выходит за пределы [0, {max_val}]"
        )


def _build_load_const(match: re.Match[str]) -> Instruction:
    """Формирует промежуточное представление команды загрузки константы."""
    addr_b = int(match.group(1))
    const_c = int(match.group(2))
    validate_range("B", addr_b, MAX_ADDR)
    validate_range("C", const_c, MAX_CONST)
    return Instruction(
        OP_LOAD_CONST, {"A": OP_LOAD_CONST, "B": addr_b, "C": const_c}
    )


def _build_read_mem(match: re.Match[str]) -> Instruction:
    """Формирует промежуточное представление команды чтения из памяти."""
    addr_b = int(match.group(1))
    addr_c = int(match.group(2))
    offset_d = int(match.group(3))
    validate_range("B", addr_b, MAX_ADDR)
    validate_range("C", addr_c, MAX_ADDR)
    validate_range("D", offset_d, MAX_OFFSET)
    return Instruction(
        OP_READ_MEM,
        {"A": OP_READ_MEM, "B": addr_b, "C": addr_c, "D": offset_d},
    )


def _build_write_mem(match: re.Match[str]) -> Instruction:
    """Формирует промежуточное представление команды записи в память."""
    addr_c = int(match.group(1))
    addr_b = int(match.group(2))
    validate_range("B", addr_b, MAX_ADDR)
    validate_range("C", addr_c, MAX_ADDR)
    return Instruction(
        OP_WRITE_MEM, {"A": OP_WRITE_MEM, "B": addr_b, "C": addr_c}
    )


def _build_sgn(match: re.Match[str]) -> Instruction:
    """Формирует промежуточное представление унарной операции sgn()."""
    addr_b = int(match.group(1))
    addr_c = int(match.group(2))
    validate_range("B", addr_b, MAX_ADDR)
    validate_range("C", addr_c, MAX_ADDR)
    return Instruction(OP_SGN, {"A": OP_SGN, "B": addr_b, "C": addr_c})


def parse_line(line: str, line_num: int) -> Instruction | None:
    """Разбирает одну строку исходного кода в объект Instruction."""
    cleaned = line.split(COMMENT_PREFIX, 1)[0].strip()
    if not cleaned:
        return None
    patterns = (
        (RE_READ_MEM, _build_read_mem),
        (RE_WRITE_MEM, _build_write_mem),
        (RE_SGN, _build_sgn),
        (RE_LOAD_CONST, _build_load_const),
    )
    for regex, builder in patterns:
        match = regex.match(cleaned)
        if match:
            return builder(match)
    raise SyntaxError(f"Синтаксическая ошибка в строке {line_num}: {cleaned}")


def parse_program(source: str) -> list[Instruction]:
    """Транслирует текст программы на языке ассемблера в список команд."""
    instructions: list[Instruction] = []
    for idx, line in enumerate(source.splitlines(), start=1):
        instr = parse_line(line, idx)
        if instr is not None:
            instructions.append(instr)
    return instructions
