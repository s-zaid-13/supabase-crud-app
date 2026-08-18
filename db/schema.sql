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

create index if not exists idx_file_metadata_uploaded_by
    on file_metadata (uploaded_by);