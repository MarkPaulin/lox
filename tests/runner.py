import difflib
import logging
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)

files = Path(__file__).parent.glob("*.lox")
executable = Path(__file__).parent.parent / "clox"

expect_prefix = "// expect: "
expect_exit_prefix = "// expect exit: "

def find_prefixed_lines(lines: list[str], prefix: str) -> list[str]:
    return [line[len(prefix):] for line in lines if line.startswith(prefix)]

def strip_debug_lines(lines: list[str]) -> list[str]:
    """strip debug lines from output

    this function is brittle! as of chapter 20ish, clox prints a lot of debug
    lines. if the first line is `== code ==`, i'm assuming it's doing that.
    i keep any lines following an OP_PRINT line, and because i can't tell the
    difference between the two times OP_PRINT appears, i'll remove any lines
    that contain that OP_ prefix. this will probably break quickly.

    Args:
        lines (list[str]): clox output split into lines

    Returns:
        list[str]: lines of output with debug statements removed
    """    
    has_debug_lines = lines[0] == "== code =="
    if not has_debug_lines: return lines
    out = [lines[idx + 1] for idx, line in enumerate(lines) if "OP_PRINT" in line]
    out = [line for line in out if "OP_" not in line]
    return out

def run_test_file(file: Path):
    logging.info(f"test file: {file}")
    text = file.read_text()
    lines = text.splitlines()
    expected = find_prefixed_lines(lines, expect_prefix)
    expected_exit = find_prefixed_lines(lines, expect_exit_prefix)

    try:
        out = subprocess.check_output([executable, file], text=True)
    except subprocess.CalledProcessError as e:
        if len(expected_exit) == 1:
            if int(expected_exit[0]) == e.returncode:
                logging.info(f"failed with expected returncode {expected_exit[0]}")
            else:
                logging.error(f"expected returncode {expected_exit[0]}, got {e.returncode}")
        else:
            logging.info(f"unexpected error, exit code {e.returncode}")
        return
    
    logging.info("ran!")
    
    if len(expected) > 0:
        out = out.splitlines()
        out = strip_debug_lines(out)

        if any(exp != got for exp, got in zip(expected, out)):
            diff = difflib.ndiff(expected,
                                 out)
            diff = "\n".join(diff)
            logging.error(f"diff:\n{diff}")
            return
    else:
        logging.info(f"no expectations found in {file}")

    logging.info("passed!")


def main():
    logging.basicConfig(level=logging.INFO)
    for file in files:
        run_test_file(file)

if __name__ == "__main__":
    main()
