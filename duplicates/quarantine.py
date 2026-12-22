import shutil
from pathlib import Path


def quarantine_duplicates(duplicate_groups, selected_folder):
    """
    Move duplicate copies into a separate folder.
    The first file in each group is kept as the original.
    """

    quarantine_folder = Path(selected_folder) / "Deleted_Duplicates"
    quarantine_folder.mkdir(parents=True, exist_ok=True)

    moved_count = 0
    errors = []
    move_history = []

    for group in duplicate_groups:
        # Keep the first file; move only the extra copies.
        duplicate_copies = group["files"][1:]

        for file_data in duplicate_copies:
            source_path = Path(file_data["path"])

            try:
                if not source_path.exists():
                    continue

                destination_path = quarantine_folder / source_path.name

                # Avoid overwriting another file with the same name.
                counter = 1
                while destination_path.exists():
                    new_name = (
                        f"{source_path.stem}_{counter}"
                        f"{source_path.suffix}"
                    )
                    destination_path = quarantine_folder / new_name
                    counter += 1

                shutil.move(str(source_path), str(destination_path))

                move_history.append({
                    "original": str(source_path),
                    "destination": str(destination_path)
                })

                moved_count += 1

            except (OSError, shutil.Error) as error:
                errors.append(f"{source_path}: {error}")

    return moved_count, errors, move_history


def restore_duplicates(move_history):
    """Restore duplicate files from quarantine to their original locations."""

    restored_count = 0
    errors = []
    remaining_history = []

    for move in reversed(move_history):
        original_path = Path(move["original"])
        destination_path = Path(move["destination"])

        try:
            if not destination_path.exists():
                errors.append(f"Quarantined file not found: {destination_path}")
                remaining_history.append(move)
                continue

            if original_path.exists():
                errors.append(f"Original location already has a file: {original_path}")
                remaining_history.append(move)
                continue

            original_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(destination_path), str(original_path))
            restored_count += 1

        except (OSError, shutil.Error) as error:
            errors.append(f"{destination_path}: {error}")
            remaining_history.append(move)

    remaining_history.reverse()
    return restored_count, errors, remaining_history