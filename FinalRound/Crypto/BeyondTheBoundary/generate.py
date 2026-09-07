#!/usr/bin/env python3
import argparse
import json
import os
import random
import re
import secrets
from pathlib import Path
from typing import Any

EDGE_DIMENSION = 96
BOUNDARY_RANK = 62
HOMOLOGY_DIMENSION = 7
EXTRA_FACES = 32


def mix_basis(vectors: list[int], rng: random.Random) -> list[int]:
    mixed = vectors.copy()
    rounds = 12 * len(mixed)
    for _ in range(rounds):
        left, right = rng.sample(range(len(mixed)), 2)
        mixed[left] ^= mixed[right]
        if rng.randrange(4) == 0:
            mixed[left], mixed[right] = mixed[right], mixed[left]
    return mixed


def nullspace_rows(equations: list[int], width: int) -> list[int]:
    pivots: dict[int, int] = {}
    for equation in equations:
        value = equation
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                value ^= pivots[pivot]
            else:
                for old_pivot, row in list(pivots.items()):
                    if (row >> pivot) & 1:
                        pivots[old_pivot] ^= value
                pivots[pivot] = value
                break

    free_bits = [bit for bit in range(width) if bit not in pivots]
    result = []
    for free_bit in free_bits:
        vector = 1 << free_bit
        for pivot in sorted(pivots):
            if (pivots[pivot] & vector).bit_count() & 1:
                vector |= 1 << pivot
        result.append(vector)
    return result


def random_combination(vectors: list[int], rng: random.Random) -> int:
    selectors = rng.getrandbits(len(vectors))
    result = 0
    for index, vector in enumerate(vectors):
        if (selectors >> index) & 1:
            result ^= vector
    return result


def serialize_vector(vector: int) -> str:
    digits = (EDGE_DIMENSION + 3) // 4
    return f"{vector:0{digits}x}"


def validate_flag(flag: str) -> None:
    if re.fullmatch(r"SkillBit\{.+\}", flag) is None:
        raise ValueError("FLAG must use the SkillBit{...} format")
    if not flag.isascii() or any(ord(character) >= 128 for character in flag):
        raise ValueError("FLAG must contain only seven-bit ASCII")


def generate_artifact(flag: str, seed: int | None = None) -> dict[str, Any]:
    validate_flag(flag)
    if seed is None:
        seed = secrets.randbits(256)
    rng = random.Random(seed)

    ambient_basis = [1 << index for index in range(EDGE_DIMENSION)]
    hidden_basis = mix_basis(ambient_basis, rng)
    boundaries = hidden_basis[:BOUNDARY_RANK]
    homology = hidden_basis[BOUNDARY_RANK : BOUNDARY_RANK + HOMOLOGY_DIMENSION]

    cycle_tests = nullspace_rows(boundaries + homology, EDGE_DIMENSION)

    face_boundaries = boundaries.copy()
    for _ in range(EXTRA_FACES):
        face_boundaries.append(random_combination(boundaries, rng))
    rng.shuffle(face_boundaries)

    message_generators = mix_basis(homology, rng)
    ciphertext = []
    for character in flag.encode("ascii"):
        chain = random_combination(boundaries, rng)
        for bit, generator in enumerate(message_generators):
            if (character >> bit) & 1:
                chain ^= generator
        ciphertext.append(chain)

    assert all(
        (row & column).bit_count() % 2 == 0
        for row in cycle_tests
        for column in face_boundaries
    )
    assert all(
        (row & chain).bit_count() % 2 == 0
        for row in cycle_tests
        for chain in ciphertext
    )

    return {
        "name": "The Boundary Containment Cipher",
        "field": "GF(2)",
        "dimensions": {
            "C0": len(cycle_tests),
            "C1": EDGE_DIMENSION,
            "C2": len(face_boundaries),
            "H1": HOMOLOGY_DIMENSION,
        },
        "boundary_1": [serialize_vector(row) for row in cycle_tests],
        "boundary_2": [serialize_vector(column) for column in face_boundaries],
        "ciphertext": [serialize_vector(chain) for chain in ciphertext],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="The Boundary generator")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("boundary.json"),
        help="path for the generated artifact",
    )
    parser.add_argument(
        "--seed",
        type=lambda value: int(value, 0),
        help="optional deterministic seed for local testing",
    )
    args = parser.parse_args()

    flag = os.environ.get("FLAG", "SkillBit{F4k3_Fl4g_F0r_T3st1ng}")
    artifact = generate_artifact(flag, args.seed)
    args.output.write_text(json.dumps(artifact, indent=2) + "\n")
    print(f"wrote {args.output}")

if __name__ == "__main__":
    main()
