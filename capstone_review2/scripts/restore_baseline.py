import argparse
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEST = PROJECT_ROOT / "datasets" / "baseline"


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore the previous datasets.zip into datasets/baseline.")
    parser.add_argument("zip_path", type=Path, help="Path to datasets.zip")
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST, help="Destination folder for extracted baseline data")
    args = parser.parse_args()

    if not args.zip_path.exists():
        raise FileNotFoundError(f"Zip file not found: {args.zip_path}")

    args.dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.zip_path, "r") as archive:
        archive.extractall(args.dest)

    print(f"Baseline dataset restored to: {args.dest}")


if __name__ == "__main__":
    main()
