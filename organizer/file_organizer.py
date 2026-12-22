
import shutil
from pathlib import Path


def organize_files(files, selected_folder):

    """
    Organize scanned files into category folders.
    Store successful moves for undo functionality.
    """

    organized_count = 0
    errors = []
    move_history = []

    base_folder = Path(selected_folder)

    for file_data in files:

        source_path = Path(file_data["path"])
        category = file_data["category"]

        try:

            category_folder = base_folder / category

            category_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            # Skip files already inside their category folder
            if category_folder in source_path.parents:
                continue

            destination_path = category_folder / source_path.name

            # Avoid overwriting existing files
            counter = 1

            while destination_path.exists():

                new_name = (
                    f"{source_path.stem}_{counter}"
                    f"{source_path.suffix}"
                )

                destination_path = category_folder / new_name
                counter += 1

            # Move file
            shutil.move(
                str(source_path),
                str(destination_path)
            )

            # Save original and destination paths
            move_history.append({
                "original": str(source_path),
                "destination": str(destination_path)
            })

            organized_count += 1

        except (OSError, shutil.Error) as error:

            errors.append(
                f"{source_path}: {error}"
            )

    return organized_count, errors, move_history


def undo_organization(move_history):

    """
    Restore files to their original locations.
    """

    restored_count = 0
    errors = []
    remaining_history = []

    # Reverse order helps restore nested file operations safely
    for move in reversed(move_history):

        original_path = Path(move["original"])
        destination_path = Path(move["destination"])

        try:

            if not destination_path.exists():

                errors.append(
                    f"Moved file not found: {destination_path}"
                )

                remaining_history.append(move)
                continue

            # Never overwrite an existing original file
            if original_path.exists():

                errors.append(
                    f"Original location already exists: {original_path}"
                )

                remaining_history.append(move)
                continue

            # Recreate original parent folders if necessary
            original_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Restore file
            shutil.move(
                str(destination_path),
                str(original_path)
            )

            restored_count += 1

        except (OSError, shutil.Error) as error:

            errors.append(
                f"{destination_path}: {error}"
            )

            remaining_history.append(move)

    # Restore the original chronological order
    remaining_history.reverse()

    return restored_count, errors, remaining_history
