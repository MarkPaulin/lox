import logging
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)

files = Path(__file__).parent.glob("*.lox")
executable = Path(__file__).parent.parent / "clox"

expect_prefix = "// expect: "

def run_test_file(file: Path):
    logging.info(f"test file: {file}")
    out = subprocess.check_output([executable, file], text = True)
    logging.info("ran!")
    lines = file.read_text()
    expected = [line[len(expect_prefix):] for line in lines if line.startswith(expect_prefix)]
    if len(expected) > 0:
        expected = "\n".join(expected)
        if expected != out:
            logging.info(f"expected:\n{expected}\ngot:\n{out}")
            return

    logging.info("passed!")


def main():
    logging.basicConfig(level=logging.INFO)
    for file in files:
        run_test_file(file)

if __name__ == "__main__":
    main()
