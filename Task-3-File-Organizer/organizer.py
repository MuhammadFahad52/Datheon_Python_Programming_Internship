import os
import shutil
from pathlib import Path
from datetime import datetime

# Extension-to-Category mapping dictionary
EXTENSION_MAP = {
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".xlsx": "Documents",
    ".xls": "Documents",
    ".csv": "Documents",
    ".pptx": "Documents",
    ".ppt": "Documents",
    ".md": "Documents",
    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    ".webp": "Images",
    ".ico": "Images",
    # Videos
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".wmv": "Videos",
    ".flv": "Videos",
    ".webm": "Videos",
    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    # Code
    ".py": "Code",
    ".js": "Code",
    ".ts": "Code",
    ".html": "Code",
    ".css": "Code",
    ".java": "Code",
    ".cpp": "Code",
    ".c": "Code",
    ".json": "Code",
    ".sql": "Code",
}


def resolve_name_collision(destination_path: Path) -> Path:
    """
    If a file with the same name already exists in the target category folder,
    appends a numeric suffix (e.g., report_1.pdf) to prevent overwriting.
    """
    if not destination_path.exists():
        return destination_path

    stem = destination_path.stem
    suffix = destination_path.suffix
    parent = destination_path.parent
    counter = 1

    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def create_demo_directory(base_dir: Path) -> Path:
    """Creates a sample cluttered directory with dummy files for safe testing."""
    demo_dir = base_dir / "sample_cluttered_folder"
    demo_dir.mkdir(exist_ok=True)

    sample_files = [
        "project_proposal.pdf",
        "meeting_notes.txt",
        "budget_2026.csv",
        "vacation_photo.jpg",
        "ui_mockup.png",
        "product_demo.mp4",
        "backup_archive.zip",
        "app_server.py",
        "index.html",
        "unknown_file.xyz",
    ]

    for filename in sample_files:
        file_path = demo_dir / filename
        if not file_path.exists():
            file_path.write_text(f"Sample content for {filename}\n", encoding="utf-8")

    return demo_dir


def organize_directory(target_dir: Path):
    """
    Scans target_dir using os.scandir(), creates category subfolders dynamically,
    and moves files safely with exception handling and detailed logging.
    """
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"[Error] Directory does not exist: '{target_dir}'")
        return

    script_path = Path(__file__).resolve()
    summary_counts = {
        "Documents": 0,
        "Images": 0,
        "Videos": 0,
        "Archives": 0,
        "Code": 0,
        "Others": 0,
    }
    skipped_count = 0
    error_count = 0
    total_moved = 0

    print("\n" + "=" * 68)
    print("AUTOMATED FILE ORGANIZER & CLEANUP UTILITY".center(68))
    print("=" * 68)
    print(f"Target Directory: {target_dir.resolve()}")
    print(f"Started At:       {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 68)

    try:
        with os.scandir(target_dir) as entries:
            for entry in entries:
                # Skip subdirectories and symlinks
                if not entry.is_file(follow_symlinks=False):
                    continue

                source_path = Path(entry.path).resolve()

                # Do not move the organizer script itself or hidden system files
                if source_path == script_path or entry.name.startswith("."):
                    skipped_count += 1
                    continue

                ext = source_path.suffix.lower()
                category = EXTENSION_MAP.get(ext, "Others")
                category_folder = target_dir / category

                try:
                    # Dynamically create the category subfolder
                    category_folder.mkdir(exist_ok=True)

                    raw_destination = category_folder / entry.name
                    final_destination = resolve_name_collision(raw_destination)

                    shutil.move(str(source_path), str(final_destination))

                    summary_counts[category] += 1
                    total_moved += 1
                    print(f"[MOVED] {entry.name:<28} -> /{category}/{final_destination.name}")

                except PermissionError:
                    error_count += 1
                    print(f"[PERMISSION DENIED] Could not move '{entry.name}' (file may be open).")
                except FileExistsError:
                    error_count += 1
                    print(f"[COLLISION ERROR] Destination already exists for '{entry.name}'.")
                except Exception as exc:
                    error_count += 1
                    print(f"[ERROR] Failed to move '{entry.name}': {exc}")

    except PermissionError:
        print(f"[Critical Error] Access denied when scanning '{target_dir}'.")
        return

    # Print formatted execution summary
    print("\n" + "=" * 68)
    print("EXECUTION SUMMARY".center(68))
    print("=" * 68)
    for category, count in summary_counts.items():
        print(f"  {category:<15}: {count} file(s)")
    print("-" * 68)
    print(f"  Total Relocated: {total_moved} file(s)")
    print(f"  Skipped Files  : {skipped_count}")
    print(f"  Errors         : {error_count}")
    print("=" * 68 + "\n")


if __name__ == "__main__":
    print("Automated File Organizer")
    print("Enter a directory path to organize, or type 'DEMO' to test on a sample folder:")
    user_input = input("> ").strip().strip('"')

    if user_input.upper() == "DEMO" or not user_input:
        base_folder = Path(__file__).resolve().parent
        target_directory = create_demo_directory(base_folder)
        print(f"\n[Info] Created demo cluttered directory at: {target_directory}")
    else:
        target_directory = Path(user_input).expanduser()

    organize_directory(target_directory)