import hashlib


def calculate_checksum(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(8192)     # Process the file in chunks to reduce memory usage

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()