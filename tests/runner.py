import difflib
import logging
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)

files = Path(__file__).parent.glob("*.lox")
executable = Path(__file__).parent.parent / "clox"

expect_prefix = "// expect: "
expect_exit_prefix = "// expect exit: "
expect_error_prefix = "// expect error: "

def find_prefixed_lines(lines: list[str], prefix: str) -> list[str]:
    return [line[len(prefix):] for line in lines if line.startswith(prefix)]

def strip_debug_lines(lines: list[str]) -> list[str]:
    """strip debug lines from output

    this function is brittle! as of chapter 22ish, clox prints a lot of debug
    lines. if the first line is `== <script> ==`, i'm assuming it's doing that.
    i keep any lines following an OP_PRINT line, and because i can't tell the
    difference between the two times OP_PRINT appears, i'll remove any lines
    that contain that OP_ prefix. this will probably break quickly.

    Args:
        lines (list[str]): clox output split into lines

    Returns:
        list[str]: lines of output with debug statements removed
    """    
    has_debug_lines = lines[0] == "== <script> =="
    if not has_debug_lines: return lines
    out = [lines[idx + 1] for idx, line in enumerate(lines) if "OP_PRINT" in line]
    out = [line for line in out if "OP_" not in line]
    return out

def run_test_file(file: Path) -> bool:
    logging.info(f"test file: {file}")
    text = file.read_text()
    lines = text.splitlines()
    expected = find_prefixed_lines(lines, expect_prefix)
    expected_exit = find_prefixed_lines(lines, expect_exit_prefix)
    expected_error = find_prefixed_lines(lines, expect_error_prefix)

    out = subprocess.run([executable, file], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if len(expected_exit) == 1:
        if int(expected_exit[0]) == out.returncode:
            logging.info(f"got expected returncode {expected_exit[0]}")
        else:
            logging.error(f"expected returncode {expected_exit[0]}, got {out.returncode}")
            return False
        if out.returncode != 0:
            if len(expected_error) > 0:
                if any(err not in out.stderr for err in expected_error):
                    exp_err = "\n".join(expected_error)
                    logging.error(f"expected error:\n{exp_err}\ngot:\n{out.stderr}")
                    return False
                else:
                    logging.info("got expected errors")
    elif out.returncode != 0:
        logging.error(f"unexpected return code: {out.returncode}")
        return False
    
    if len(expected) > 0:
        got = out.stdout.splitlines()
        got = strip_debug_lines(got)

        if any(exp != actual for exp, actual in zip(expected, got)):
            diff = difflib.ndiff(expected,
                                 got)
            diff = "\n".join(diff)
            logging.error(f"diff:\n{diff}")
            return False
        else:
            logging.info("got all expected outputs")
    else:
        logging.info(f"no expectations found in {file}")

    logging.info("passed!")
    return True


def main():
    logging.basicConfig(level=logging.INFO)
    had_error = False
    for file in files:
        if not run_test_file(file):
            had_error = True

    if had_error:
        logging.error("got errors!")
    else:
        logging.info("all tests passed")

if __name__ == "__main__":
    main()
