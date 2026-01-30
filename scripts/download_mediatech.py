#!/usr/bin/env python3
"""
Download latest parquet files from a HuggingFace dataset to a local directory.

Usage:
    python download_hf_dataset.py
    python download_hf_dataset.py --repo AgentPublic/data-gouv-datasets-catalog --output ./data
    python download_hf_dataset.py --pattern "*-latest/*.parquet"
"""

import argparse
import shutil
import sys
from pathlib import Path

try:
    from huggingface_hub import HfApi, hf_hub_download
except ImportError:
    print("❌ Error: huggingface_hub not installed")
    print("   Install with: pip install huggingface_hub")
    sys.exit(1)


def download_dataset_files(
    repo_id: str,
    output_dir: str = "../huggingface",
    pattern: str = "*latest*.parquet",
    flatten: bool = True,
) -> int:
    """
    Download parquet files from HuggingFace dataset.

    Args:
        repo_id: HuggingFace dataset repository ID (e.g., "user/dataset-name")
        output_dir: Local directory to save files
        pattern: Pattern to filter files (default: files with 'latest' in path)
        flatten: If True, save files directly in output_dir (ignore subdirectories)

    Returns:
        Number of files downloaded
    """
    api = HfApi()

    print(f"🔍 Searching {repo_id} for parquet files...")

    try:
        all_files = api.list_repo_files(repo_id=repo_id, repo_type="dataset")
    except Exception as e:
        print(f"❌ Error accessing repository: {e}")
        return 0

    # Filter files
    parquet_files = [
        f for f in all_files if f.endswith(".parquet") and "latest" in f.lower()
    ]

    if not parquet_files:
        print("⚠️  No parquet files found matching pattern")
        return 0

    print(f"\n📦 Found {len(parquet_files)} file(s):")
    for f in parquet_files:
        print(f"   • {f}")

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Download files
    print(f"\n⬇️  Downloading to {output_dir}/")
    downloaded_count = 0

    for filename in parquet_files:
        try:
            # Download to HF cache first
            temp_path = hf_hub_download(
                repo_id=repo_id, filename=filename, repo_type="dataset"
            )

            # Determine target path
            if flatten:
                target_filename = Path(filename).name
            else:
                target_filename = filename

            target_path = output_path / target_filename
            target_path.parent.mkdir(parents=True, exist_ok=True)

            # Copy to target location
            shutil.copy2(temp_path, target_path)

            print(f"   ✅ {target_filename}")
            downloaded_count += 1

        except Exception as e:
            print(f"   ❌ Failed to download {filename}: {e}")

    print(
        f"\n🎉 Successfully downloaded {downloaded_count}/{len(parquet_files)} file(s)"
    )
    return downloaded_count


def main():
    parser = argparse.ArgumentParser(
        description="Download latest parquet files from HuggingFace dataset",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s
  %(prog)s --repo AgentPublic/data-gouv-datasets-catalog
  %(prog)s --repo user/dataset --output ./my-data --no-flatten
        """,
    )

    parser.add_argument(
        "--repo",
        default="AgentPublic/data-gouv-datasets-catalog",
        help="HuggingFace dataset repository ID (default: AgentPublic/data-gouv-datasets-catalog)",
    )

    parser.add_argument(
        "--output",
        default="../huggingface",
        help="Output directory for downloaded files (default: ../huggingface)",
    )

    parser.add_argument(
        "--no-flatten",
        action="store_true",
        help="Preserve directory structure from repository",
    )

    args = parser.parse_args()

    # Download files
    count = download_dataset_files(
        repo_id=args.repo, output_dir=args.output, flatten=not args.no_flatten
    )

    # Exit with appropriate status
    sys.exit(0 if count > 0 else 1)


if __name__ == "__main__":
    main()
