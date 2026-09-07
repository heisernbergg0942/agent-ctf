#!/usr/bin/env python3
import argparse
import json
import string
from pathlib import Path


KNOWN_PREFIX = "SkillBit{"
KNOWN_SUFFIX = "}"


def row_reduce(rows):
    pivots = {}
    for row in rows:
        value = row
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                value ^= pivots[pivot]
            else:
                for old_pivot, old_row in list(pivots.items()):
                    if (old_row >> pivot) & 1:
                        pivots[old_pivot] ^= value
                pivots[pivot] = value
                break
    return pivots


def nullspace_rows(equations, width):
    pivots = row_reduce(equations)
    free_bits = [bit for bit in range(width) if bit not in pivots]
    result = []
    for free_bit in free_bits:
        vector = 1 << free_bit
        for pivot in sorted(pivots):
            if (pivots[pivot] & vector).bit_count() & 1:
                vector |= 1 << pivot
        result.append(vector)
    return result


def add_to_labeled_basis(basis, vector, label):
    value = vector
    current_label = label
    while value:
        pivot = value.bit_length() - 1
        if pivot in basis:
            value ^= basis[pivot][0]
            current_label ^= basis[pivot][1]
        else:
            basis[pivot] = (value, current_label)
            return True
    return False


def reduce_to_label(basis, vector):
    value = vector
    label = 0
    while value:
        pivot = value.bit_length() - 1
        if pivot not in basis:
            raise ValueError("ciphertext vector is outside the expected span")
        value ^= basis[pivot][0]
        label ^= basis[pivot][1]
    return label


def quotient_coordinates(boundaries, tests, ciphertext, width, quotient_dimension):
    cycles_plus_messages = nullspace_rows(tests, width)

    basis = {}
    for boundary in boundaries:
        add_to_labeled_basis(basis, boundary, 0)

    complement_size = 0
    for vector in cycles_plus_messages:
        if add_to_labeled_basis(basis, vector, 1 << complement_size):
            complement_size += 1
            if complement_size == quotient_dimension:
                break

    if complement_size != quotient_dimension:
        raise ValueError("could not build quotient basis")

    return [reduce_to_label(basis, vector) for vector in ciphertext]


def recover_linear_map(coordinates):
    known = [(coordinates[index], character) for index, character in enumerate(KNOWN_PREFIX)]
    if KNOWN_SUFFIX:
        known.append((coordinates[-1], KNOWN_SUFFIX))

    coefficients = []
    for bit in range(7):
        matches = []
        for coefficient in range(1 << 7):
            if all(
                ((coefficient & coord).bit_count() & 1) == ((ord(character) >> bit) & 1)
                for coord, character in known
            ):
                matches.append(coefficient)
        if len(matches) != 1:
            raise ValueError(f"plaintext bit {bit} has {len(matches)} candidate maps")
        coefficients.append(matches[0])
    return coefficients


def decode(coordinates, coefficients):
    decoded = []
    for coordinate in coordinates:
        value = 0
        for bit, coefficient in enumerate(coefficients):
            value |= ((coefficient & coordinate).bit_count() & 1) << bit
        decoded.append(chr(value))
    return "".join(decoded)


def main():
    parser = argparse.ArgumentParser(description="Solve The Boundary Containment Cipher")
    parser.add_argument(
        "artifact",
        nargs="?",
        default=Path(__file__).with_name("boundary.json"),
        type=Path,
        help="path to boundary.json",
    )
    args = parser.parse_args()

    artifact = json.loads(args.artifact.read_text())
    width = artifact["dimensions"]["C1"]
    quotient_dimension = artifact["dimensions"]["H1"]
    tests = [int(value, 16) for value in artifact["boundary_1"]]
    boundaries = [int(value, 16) for value in artifact["boundary_2"]]
    ciphertext = [int(value, 16) for value in artifact["ciphertext"]]

    coordinates = quotient_coordinates(
        boundaries,
        tests,
        ciphertext,
        width,
        quotient_dimension,
    )
    coefficients = recover_linear_map(coordinates)
    flag = decode(coordinates, coefficients)

    printable = set(string.printable)
    if not flag.startswith(KNOWN_PREFIX) or not flag.endswith(KNOWN_SUFFIX):
        raise ValueError("decoded text does not match expected flag wrapper")
    if any(character not in printable for character in flag):
        raise ValueError("decoded text contains non-printable characters")

    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
