"""CSV input contract shared by the portfolio tools."""
import csv
import io
import math


def rows(text, header, strings=()):
    reader = csv.DictReader(io.StringIO(text.strip()))
    if reader.fieldnames != header.split(","):
        raise ValueError("Expected columns in this order — " + header)
    output = []
    for line, row in enumerate(reader, 2):
        if None in row or not all(v and v.strip() for v in row.values()):
            raise ValueError(f"Check the number of fields on line {line}")
        for key, raw in row.items():
            value = raw.strip()
            if key not in strings:
                value = float(value)
                if not math.isfinite(value) or abs(value) > 1e10:
                    raise ValueError("Number outside supported range")
            row[key] = value
        output.append(row)
        if len(output) > 20000:
            raise ValueError("Limit input to 20,000 rows")
    if not output:
        raise ValueError("Add at least one observation")
    return output


def require(condition, message):
    if not condition:
        raise ValueError(message)
