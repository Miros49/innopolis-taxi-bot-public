from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent / "src"))

from main import run  # noqa: E402


if __name__ == "__main__":
    run()
