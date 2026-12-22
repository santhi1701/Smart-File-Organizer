
import hashlib


def calculate_file_hash(file_path):
    """
    Calculate the SHA-256 hash of a file.
    """

    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:

            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except OSError:
        return None


def find_duplicates(files):
    """
    Find duplicate files using their SHA-256 hashes.
    """

    hash_groups = {}

    for file_data in files:

        file_path = file_data["path"]

        file_hash = calculate_file_hash(file_path)

        if file_hash is None:
            continue

        if file_hash not in hash_groups:
            hash_groups[file_hash] = []

        hash_groups[file_hash].append(file_data)

    duplicates = []

    for file_hash, file_list in hash_groups.items():

        if len(file_list) > 1:

            duplicates.append({
                "hash": file_hash,
                "files": file_list
            })

    return duplicates
