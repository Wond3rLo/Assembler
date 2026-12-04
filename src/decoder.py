"""Модуль декодирования машинного кода УВМ в промежуточное представление."""

from encoder import (
    BYTE_ORDER,
    SHIFT_B,
    SHIFT_C,
    SHIFT_D,
    SIZE_LOAD_CONST,
    SIZE_READ_MEM,
    SIZE_SGN,
    SIZE_WRITE_MEM,
)
from parser import (
    Instruction,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_SGN,
    OP_WRITE_MEM,
)

MASK_OPCODE = (1 << 4) - 1
MASK_21 = (1 << 21) - 1
MASK_15 = (1 << 15) - 1
MASK_10 = (1 << 10) - 1

OPCODE_SIZES = {
    OP_LOAD_CONST: SIZE_LOAD_CONST,
    OP_READ_MEM: SIZE_READ_MEM,
    OP_WRITE_MEM: SIZE_WRITE_MEM,
    OP_SGN: SIZE_SGN,
}


def get_instruction_size(opcode: int) -> int:
    """Возвращает размер команды в байтах по её коду операции."""
    size = OPCODE_SIZES.get(opcode)
    if size is None:
        raise ValueError(f"Неизвестный код операции: {opcode}")
    return size


def decode_instruction(raw: bytes) -> Instruction:
    """Декодирует байтовую последовательность одной команды в IR."""
    word = int.from_bytes(raw, BYTE_ORDER)
    opcode = word & MASK_OPCODE
    addr_b = (word >> SHIFT_B) & MASK_21
    if opcode == OP_LOAD_CONST:
        const_c = (word >> SHIFT_C) & MASK_15
        return Instruction(opcode, {"A": opcode, "B": addr_b, "C": const_c})
    addr_c = (word >> SHIFT_C) & MASK_21
    if opcode == OP_READ_MEM:
        offset_d = (word >> SHIFT_D) & MASK_10
        fields = {"A": opcode, "B": addr_b, "C": addr_c, "D": offset_d}
        return Instruction(opcode, fields)
    if opcode in (OP_WRITE_MEM, OP_SGN):
        return Instruction(opcode, {"A": opcode, "B": addr_b, "C": addr_c})
    raise ValueError(f"Неподдерживаемый код операции: {opcode}")
