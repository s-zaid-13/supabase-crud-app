# 📦 Supabase CRUD App

### File & Metadata Manager

A full-stack file management system built with **Supabase**, featuring Postgres database storage, Supabase Storage, Deno Edge Functions, a Python service layer, a terminal CLI, and a Streamlit UI — all running locally.

The project demonstrates a complete backend flow where files are validated server-side by an Edge Function before reaching storage, metadata is stored in Postgres, and both the CLI and Streamlit UI share the same service layer without duplicating business logic.

---

## ✨ Features

- **Create** — Upload a file, validate it server-side, store it in Supabase Storage, and save its metadata in Postgres.
- **Read** — List all files, optionally filter by uploader, and download files back to disk.
- **Update** — Rename file metadata or replace the underlying file with re-validation.
- **Delete** — Remove both the storage object and its metadata record.
- **Server-side validation** — Validate file type and size through a Supabase Edge Function before upload.
- **Shared service layer** — CLI and Streamlit UI use the same backend service layer.
- **Modular architecture** — Database, storage, validation, business logic, CLI, and UI are separated into dedicated modules.

---

## 🏗️ Architecture

```text
supabase-crud-app/
│
├── .env
├── .env.example
├── config.py
├── requirements.txt
│
├── db/
│   ├── schema.sql
│   └── db.py
│
├── storage/
│   └── storage.py
│
├── supabase/
│   └── functions/
│       └── validate-file/
│           ├── index.ts
│           └── deno.json
│
├── services/
│   └── file_service.py
│
├── cli/
│   └── cli.py
│
└── ui/
    └── app.py
```

### Design Principle

`services/file_service.py` is the **single source of truth for business logic**.

Both `cli/cli.py` and `ui/app.py` act as thin presentation layers and communicate with the application through the service layer rather than accessing Supabase directly.

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Database | Supabase Postgres |
| File Storage | Supabase Storage |
| Server-side Logic | Supabase Edge Functions |
| Edge Runtime | Deno |
| Backend | Python 3.11+ |
| Supabase Client | `supabase-py` |
| UI | Streamlit |

---

## ⚙️ Setup

### 1. Create a Supabase Project

Create a project from [Supabase](https://supabase.com).

Then:

1. Open **Storage**.
2. Create a private bucket named `user-files`.
3. Open **SQL Editor**.
4. Run the contents of `db/schema.sql`.

---

### 2. Get Your API Credentials

Go to:

```text
Project Settings → API Keys
```

Copy:

- Project URL
- **Secret key**

The Secret key is used by the backend for privileged operations.

> **Important:** Never expose the Secret key in client-side code or commit it to Git.

---

### 3. Configure Environment Variables

Copy the environment template:

```bash
cp .env.example .env
```

Then configure:

```env
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_SERVICE_ROLE_KEY=sb_secret_your_key_here
SUPABASE_BUCKET=user-files
```

---

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ⚡ Deploying the Edge Function

The `validate-file` Edge Function validates file type and size **before the file is uploaded to Supabase Storage**.

### Install Supabase CLI

```bash
npm install -g supabase
```

Login:

```bash
supabase login
```

Link the project:

```bash
supabase link --project-ref your-project-ref
```

### Deploy

```bash
supabase functions deploy validate-file
```

### Disable JWT Verification

In the Supabase Dashboard:

```text
Edge Functions
→ validate-file
→ Settings
→ Verify JWT with legacy secret
→ OFF
```

The function handles authentication using the newer API key system, so the legacy JWT verification is not required for this setup.

---

## 🧪 Test the Edge Function

You can test the deployed function directly:

```bash
curl -X POST "https://your-project-ref.supabase.co/functions/v1/validate-file" \
  -H "apikey: YOUR_SECRET_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"filename\":\"report.pdf\",\"file_type\":\"application/pdf\",\"file_size\":204800}"
```

Expected response:

```json
{
  "valid": true,
  "extension": "pdf",
  "checked_at": "2026-08-18T08:30:00.000Z"
}
```

---

## ▶️ Running the Application

### Terminal CLI

Run:

```bash
python -m cli.cli
```

The CLI provides a menu-driven interface for:

- Uploading files
- Listing files
- Downloading files
- Updating metadata
- Replacing files
- Deleting files

### Streamlit UI

Run:

```bash
streamlit run ui/app.py
```

The application opens locally at:

```text
http://localhost:8501
```

The UI provides three main sections:

- **Upload**
- **Browse Files**
- **Manage**

> This project currently runs locally and has not been deployed to Streamlit Community Cloud or another hosting platform.

---

## 🔄 File Upload Flow

The complete upload process works as follows:

```text
1. User selects a file
        ↓
2. Python reads filename, MIME type, and size
        ↓
3. File Service calls the Edge Function
        ↓
4. Edge Function validates type and size
        ↓
5. Validation passes?
       ↙        ↘
     No          Yes
     ↓            ↓
  Reject      Upload to Storage
                  ↓
            Insert metadata
                  ↓
             PostgreSQL
```

### Validation Rules

The Edge Function checks:

- Allowed file type
- File extension
- File size
- Maximum file size of **10 MB**

Only files that pass validation are uploaded to Supabase Storage.

This keeps the validation logic on the server rather than relying solely on client-side checks.

---

## 🗄️ Database Schema

The project uses a `file_metadata` table to store information about uploaded files.

```sql
create table if not exists file_metadata (
    id uuid primary key default gen_random_uuid(),
    filename text not null,
    storage_path text not null,
    uploaded_by text,
    file_size bigint,
    file_type text,
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);
```

### Stored Metadata

| Column | Description |
|---|---|
| `id` | Unique file identifier |
| `filename` | Original file name |
| `storage_path` | Supabase Storage path |
| `uploaded_by` | User/uploader identifier |
| `file_size` | File size in bytes |
| `file_type` | MIME type |
| `created_at` | Upload timestamp |
| `updated_at` | Last update timestamp |

### Row Level Security

RLS is intentionally left disabled for this project.

The backend connects using the **Secret key** for privileged operations, so the current architecture does not rely on RLS for authorization.

---

## 🧪 Testing Individual Modules

Each layer can be tested independently before running the complete application.

### Database Layer

```python
from db.db import create_metadata, list_metadata

create_metadata(
    "test.txt",
    "test/test.txt",
    "ali",
    1024,
    "text/plain"
)

print(list_metadata())
```

### Storage Layer

```python
from storage.storage import upload_file, download_file

upload_file(
    "sample.txt",
    "test/sample.txt"
)

download_file(
    "test/sample.txt",
    "downloaded_sample.txt"
)
```

### Full Service Layer

```python
from services.file_service import (
    create_file,
    list_files,
    delete_file
)

record = create_file(
    "sample.txt",
    "ali"
)

print(list_files())

delete_file(record["id"])
```

---


## 📚 Learning Outcomes

This project demonstrates:

- Building a modular Supabase-backed Python application
- Separating database, storage, business logic, and presentation layers
- Managing files with Supabase Storage
- Storing file metadata in Postgres
- Creating and deploying Deno Edge Functions
- Performing server-side file validation
- Sharing one service layer between CLI and Streamlit
- Building complete CRUD functionality around file management
- Working with Supabase's newer API key system

---

## 👤 Author

**Samama Zaid** 

---

