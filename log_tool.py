import argparse
from pathlib import Path

LOG_FILE = Path("logs.txt")
DEFAULT_OUT = "filtered_logs.txt"
ALLOWED_LEVELS = {"INFO", "WARN", "ERROR"}

def parse_line(line: str):
    line = line.strip()
    if not line:
        return None
    parts = [part.strip() for part in line.split('|')]
    if len(parts) != 4:
        return None
    timestamp, level, service, message = parts
    return (timestamp, level, service, message)

def is_valid_level(level: str) -> bool:
    return level.upper() in ALLOWED_LEVELS

def matches_filters(level, service, level_filter, service_filter) -> bool:
    if level_filter is not None and level != level_filter:
        return False
    if service_filter is not None and service != service_filter:
        return False
    return True

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Filter cloud logs by level and/or service.")
    parser.add_argument('--level', type=str, help='Filter by log level (INFO, WARN, ERROR)')
    parser.add_argument('--service', type=str, help='Filter by service name')
    parser.add_argument('--out', type=str, default=DEFAULT_OUT, help='Output filename')
    return parser

def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    level_filter = args.level.upper() if getattr(args, "level", None) else None
    service_filter = args.service if getattr(args, "service", None) else None
    out_path = Path(args.out)

    if not LOG_FILE.exists():
        print(f"ERROR: Cannot find {LOG_FILE}. Put logs.txt in the same folder as this file.")
        return

    total_valid_scanned = 0
    lines_written = 0
    output_lines = []

    with open(LOG_FILE, 'r') as f:
        for line in f:
            parsed = parse_line(line)
            if parsed is None:
                continue
            timestamp, level, service, message = parsed
            level = level.upper()
            if level not in ALLOWED_LEVELS:
                continue
            total_valid_scanned += 1
            if matches_filters(level, service, level_filter, service_filter):
                output_lines.append(f"{timestamp} | {level} | {service} | {message}")
                lines_written += 1

    with open(out_path, 'w') as f:
        for line in output_lines:
            f.write(line + '\n')

    print(f"Valid lines scanned: {total_valid_scanned}")
    print(f"Lines written: {lines_written}")
    print(f"Output file: {out_path}")

if __name__ == "__main__":
    main()