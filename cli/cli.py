import sys
from services import file_service


def print_menu():
    print("\n=== Supabase File Manager ===")
    print("1. Upload a file")
    print("2. List files")
    print("3. Download a file")
    print("4. Update file metadata")
    print("5. Replace file content")
    print("6. Delete a file")
    print("7. Exit")


def handle_upload():
    local_path = input("Path to local file: ").strip()
    uploaded_by = input("Your username: ").strip()

    try:
        record = file_service.create_file(local_path, uploaded_by)
        print(f"Uploaded successfully. Record id: {record['id']}")
    except Exception as e:
        print(f"Upload failed: {e}")


def handle_list():
    uploaded_by = input("Filter by username (leave blank for all): ").strip() or None
    files = file_service.list_files(uploaded_by)

    if not files:
        print("No files found.")
        return

    for f in files:
        print(
            f"- [{f['id']}] {f['filename']} ({f['file_size']} bytes) uploaded by {f['uploaded_by']}"
        )


def handle_download():
    record_id = input("Record id: ").strip()
    destination = input("Save to path: ").strip()

    try:
        file_service.read_file(record_id, destination)
        print(f"File downloaded to {destination}")
    except Exception as e:
        print(f"Download failed: {e}")


def handle_update_metadata():
    record_id = input("Record id: ").strip()
    new_filename = input("New filename (leave blank to skip): ").strip()

    fields = {}
    if new_filename:
        fields["filename"] = new_filename

    try:
        updated = file_service.update_file(record_id, **fields)
        print(f"Updated record: {updated}")
    except Exception as e:
        print(f"Update failed: {e}")


def handle_replace_file():
    record_id = input("Record id: ").strip()
    new_local_path = input("Path to new file: ").strip()

    try:
        updated = file_service.update_file(record_id, new_local_path=new_local_path)
        print(f"File replaced. Updated record: {updated}")
    except Exception as e:
        print(f"Replace failed: {e}")


def handle_delete():
    record_id = input("Record id: ").strip()

    try:
        file_service.delete_file(record_id)
        print("File deleted successfully.")
    except Exception as e:
        print(f"Delete failed: {e}")


def main():
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            handle_upload()
        elif choice == "2":
            handle_list()
        elif choice == "3":
            handle_download()
        elif choice == "4":
            handle_update_metadata()
        elif choice == "5":
            handle_replace_file()
        elif choice == "6":
            handle_delete()
        elif choice == "7":
            print("Goodbye.")
            sys.exit(0)
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
