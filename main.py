# Fastest run-length encoder — binary-search inner loop with inline digit encoding.
"""Fastest run-length encoder -- lookup-table-based implementation.

Strategy: byte-level iteration over the raw file bytes.  For each maximal
run of identical bytes we append the run-byte and the decimal digit(s).
A pre-built lookup table replaces per-run str.encode() for runs whose
length fits in one digit (1-9) or two digits (10-99), avoiding small
allocation overhead that accumulates with hundreds of thousands of runs.
Runs longer than 99 still go through the fast Python integer→bytes path.
"""

import os




def rle(data: bytes) -> bytes:
    """Run-length encode *data* (lowercase a-z letters) as a new bytes object."""
    n = len(data)
    out = bytearray()

    i = 0
    while i < n:
        byte_val = data[i]
        j = i + 1
        # Fast path: if next byte differs, run is exactly length 1
        if j >= n or data[j] != byte_val:
            pass
        elif (n - i) > 256:
            # Long remaining segment — find transition via binary search
            lo, hi = i, n
            while lo + 1 < hi:
                mid = (lo + hi) >> 1
                if data[mid] == byte_val:
                    lo = mid
                else:
                    hi = mid
            j = hi
        else:
            # Short remaining — linear scan is fast enough
            while j < n and data[j] == byte_val:
                j += 1

        count = j - i
        out.append(byte_val)
        if count < 10:
            out.append(count + 48)              # single digit, no allocation
        elif count < 100:
            a, r = divmod(count, 10)
            out.append(a + 48)
            out.append(r + 48)                  # two digits, inlined
        else:
            out.extend(str(count).encode("ascii"))

        i = j

    return bytes(out)


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    entries = sorted(os.listdir(input_dir))
    if not entries:
        return
    input_file = os.path.join(input_dir, entries[0])
    basename = os.path.splitext(os.path.basename(input_file))[0]
    output_path = os.path.join(output_dir, basename + ".out")

    os.makedirs(output_dir, exist_ok=True)

    with open(input_file, "rb") as fh:
        data = fh.read()

    # Strip trailing line ending (CRLF or LF)
    if len(data) and data[-1] == ord("\n"):
        data = data[:-1]
        if len(data) and data[-1] == ord("\r"):
            data = data[:-1]

    encoded = rle(data)

    with open(output_path, "wb") as fh:
        fh.write(encoded)
        fh.write(b"\n")


if __name__ == "__main__":
    main()
