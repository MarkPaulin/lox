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
    text = file.read_text()
    lines = text.splitlines()
    expected = [line[len(expect_prefix):] for line in lines if line.startswith(expect_prefix)]
    if len(expected) > 0:
        expected = "\n".join(expected) + "\n"
        if expected != out:
            logging.error(f"expected:\n{expected}\ngot:\n{out}")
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
