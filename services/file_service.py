import os
import uuid
import requests
from db import db
from storage import storage
from config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

EDGE_FUNCTION_URL = f"{SUPABASE_URL}/functions/v1/validate-file"


def create_file(local_path: str, uploaded_by: str) -> dict:
    filename = os.path.basename(local_path)
    file_size = storage.get_file_size(local_path)
    file_type = storage._guess_content_type(local_path)

    validation = _validate_with_edge_function(filename, file_type, file_size)
    if not validation.get("valid"):
        raise ValueError(f"File rejected by validation: {validation.get('error')}")

    storage_path = f"{uploaded_by}/{uuid.uuid4()}_{filename}"
    storage.upload_file(local_path, storage_path)

    return db.create_metadata(
        filename=filename,
        storage_path=storage_path,
        uploaded_by=uploaded_by,
        file_size=file_size,
        file_type=file_type,
    )


def read_file(record_id: str, destination_path: str) -> dict:
    metadata = db.get_metadata(record_id)
    if not metadata:
        raise ValueError(f"No record found for id {record_id}")

    storage.download_file(metadata["storage_path"], destination_path)
    return metadata


def list_files(uploaded_by: str | None = None) -> list[dict]:
    return db.list_metadata(uploaded_by)


def update_file(
    record_id: str, new_local_path: str | None = None, **metadata_fields
) -> dict:
    metadata = db.get_metadata(record_id)
    if not metadata:
        raise ValueError(f"No record found for id {record_id}")

    if new_local_path:
        file_size = storage.get_file_size(new_local_path)
        file_type = storage._guess_content_type(new_local_path)

        validation = _validate_with_edge_function(
            os.path.basename(new_local_path), file_type, file_size
        )
        if not validation.get("valid"):
            raise ValueError(f"File rejected by validation: {validation.get('error')}")

        storage.replace_file(new_local_path, metadata["storage_path"])
        metadata_fields["file_size"] = file_size
        metadata_fields["file_type"] = file_type

    return db.update_metadata(record_id, **metadata_fields)


def delete_file(record_id: str) -> bool:
    metadata = db.get_metadata(record_id)
    if not metadata:
        raise ValueError(f"No record found for id {record_id}")

    storage.delete_file(metadata["storage_path"])
    return db.delete_metadata(record_id)


def _validate_with_edge_function(filename: str, file_type: str, file_size: int) -> dict:
    response = requests.post(
        EDGE_FUNCTION_URL,
        headers={
            "apikey": SUPABASE_SERVICE_ROLE_KEY,
            "Content-Type": "application/json",
        },
        json={"filename": filename, "file_type": file_type, "file_size": file_size},
        timeout=10,
    )

    print("DEBUG status code:", response.status_code)
    print("DEBUG response body:", response.text)

    if response.status_code != 200:
        try:
            error_body = response.json()
        except ValueError:
            error_body = {}
        return {
            "valid": False,
            "error": error_body.get("error")
            or error_body.get("message")
            or "Validation failed",
        }

    return response.json()
