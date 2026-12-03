"""Модуль кодирования промежуточного представления команд УВМ в машинный
код."""

from parser import (
    Instruction,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_SGN,
    OP_WRITE_MEM,
)

SIZE_LOAD_CONST = 5
SIZE_READ_MEM = 7
SIZE_WRITE_MEM = 6
SIZE_SGN = 6

SHIFT_B = 4
SHIFT_C = 25
SHIFT_D = 46

BYTE_ORDER = "little"


def _encode_load_const(fields: dict[str, int]) -> bytes:
    """Кодирует команду загрузки константы в 5-байтовую последовательность."""
    word = (
        fields["A"]
        | (fields["B"] << SHIFT_B)
        | (fields["C"] << SHIFT_C)
    )
    return word.to_bytes(SIZE_LOAD_CONST, BYTE_ORDER)


def _encode_read_mem(fields: dict[str, int]) -> bytes:
    """Кодирует команду чтения из памяти в 7-байтовую последовательность."""
    word = (
        fields["A"]
        | (fields["B"] << SHIFT_B)
        | (fields["C"] << SHIFT_C)
        | (fields["D"] << SHIFT_D)
    )
    return word.to_bytes(SIZE_READ_MEM, BYTE_ORDER)


def _encode_write_mem(fields: dict[str, int]) -> bytes:
    """Кодирует команду записи в память в 6-байтовую последовательность."""
    word = (
        fields["A"]
        | (fields["B"] << SHIFT_B)
        | (fields["C"] << SHIFT_C)
    )
    return word.to_bytes(SIZE_WRITE_MEM, BYTE_ORDER)


def _encode_sgn(fields: dict[str, int]) -> bytes:
    """Кодирует унарную операцию sgn() в 6-байтовую последовательность."""
    word = (
        fields["A"]
        | (fields["B"] << SHIFT_B)
        | (fields["C"] << SHIFT_C)
    )
    return word.to_bytes(SIZE_SGN, BYTE_ORDER)


def encode_instruction(instr: Instruction) -> bytes:
    """Преобразует одну команду из IR в двоичное представление."""
    encoders = {
        OP_LOAD_CONST: _encode_load_const,
        OP_READ_MEM: _encode_read_mem,
        OP_WRITE_MEM: _encode_write_mem,
        OP_SGN: _encode_sgn,
    }
    encoder = encoders.get(instr.opcode)
    if encoder is None:
        raise ValueError(f"Неизвестный код операции: {instr.opcode}")
    return encoder(instr.fields)


def encode_program(instructions: list[Instruction]) -> bytes:
    """Транслирует список команд IR в единый поток машинного кода."""
    return b"".join(encode_instruction(ins) for ins in instructions)
