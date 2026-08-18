import os
from config import get_client, SUPABASE_BUCKET


def upload_file(local_path: str, storage_path: str) -> str:
    client = get_client()
    with open(local_path, "rb") as f:
        file_bytes = f.read()

    content_type = _guess_content_type(local_path)
    client.storage.from_(SUPABASE_BUCKET).upload(
        path=storage_path,
        file=file_bytes,
        file_options={"content-type": content_type, "upsert": "false"},
    )
    return storage_path


def download_file(storage_path: str, destination_path: str) -> str:
    client = get_client()
    file_bytes = client.storage.from_(SUPABASE_BUCKET).download(storage_path)

    os.makedirs(os.path.dirname(destination_path) or ".", exist_ok=True)
    with open(destination_path, "wb") as f:
        f.write(file_bytes)

    return destination_path


def replace_file(local_path: str, storage_path: str) -> str:
    client = get_client()
    with open(local_path, "rb") as f:
        file_bytes = f.read()

    content_type = _guess_content_type(local_path)
    client.storage.from_(SUPABASE_BUCKET).upload(
        path=storage_path,
        file=file_bytes,
        file_options={"content-type": content_type, "upsert": "true"},
    )
    return storage_path


def delete_file(storage_path: str) -> bool:
    client = get_client()
    response = client.storage.from_(SUPABASE_BUCKET).remove([storage_path])
    return len(response) > 0


def get_file_size(local_path: str) -> int:
    return os.path.getsize(local_path)


def _guess_content_type(local_path: str) -> str:
    import mimetypes

    content_type, _ = mimetypes.guess_type(local_path)
    return content_type or "application/octet-stream"
