from datetime import datetime, timezone
from config import get_client

TABLE_NAME = "file_metadata"


def create_metadata(
    filename: str, storage_path: str, uploaded_by: str, file_size: int, file_type: str
) -> dict:
    client = get_client()
    payload = {
        "filename": filename,
        "storage_path": storage_path,
        "uploaded_by": uploaded_by,
        "file_size": file_size,
        "file_type": file_type,
    }
    response = client.table(TABLE_NAME).insert(payload).execute()
    return response.data[0]


def get_metadata(record_id: str) -> dict | None:
    client = get_client()
    response = client.table(TABLE_NAME).select("*").eq("id", record_id).execute()
    return response.data[0] if response.data else None


def list_metadata(uploaded_by: str | None = None) -> list[dict]:
    client = get_client()
    query = client.table(TABLE_NAME).select("*").order("created_at", desc=True)
    if uploaded_by:
        query = query.eq("uploaded_by", uploaded_by)
    response = query.execute()
    return response.data


def update_metadata(record_id: str, **fields) -> dict | None:
    if not fields:
        return get_metadata(record_id)

    client = get_client()
    fields["updated_at"] = datetime.now(timezone.utc).isoformat()
    response = client.table(TABLE_NAME).update(fields).eq("id", record_id).execute()
    return response.data[0] if response.data else None


def delete_metadata(record_id: str) -> bool:
    client = get_client()
    response = client.table(TABLE_NAME).delete().eq("id", record_id).execute()
    return len(response.data) > 0
