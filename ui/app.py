import streamlit as st
import tempfile
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import file_service

st.set_page_config(
    page_title="Supabase File Manager",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    .stApp {
        background: linear-gradient(180deg, #0f1117 0%, #14161f 100%);
    }
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    #MainMenu, footer, header {visibility: hidden;}
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    .hero {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%);
        border-radius: 20px;
        padding: 2.2rem 2.5rem;
        margin-bottom: 1.8rem;
        box-shadow: 0 10px 40px rgba(99, 102, 241, 0.25);
    }
    .hero h1 {
        color: white;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero p {
        color: rgba(255,255,255,0.85);
        margin: 0.4rem 0 0 0;
        font-size: 0.95rem;
    }

    .stat-card {
        background: #1a1d2b;
        border: 1px solid #2a2d3d;
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    .stat-card:hover {
        border-color: #6366f1;
        transform: translateY(-2px);
    }
    .stat-value {
        font-size: 1.6rem;
        font-weight: 800;
        color: #ffffff;
    }
    .stat-label {
        font-size: 0.78rem;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.2rem;
    }

    .file-card {
        background: #1a1d2b;
        border: 1px solid #2a2d3d;
        border-radius: 14px;
        padding: 1rem 1.3rem;
        margin-bottom: 0.7rem;
        transition: all 0.2s ease;
    }
    .file-card:hover {
        border-color: #6366f1;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
    }
    .file-name {
        font-weight: 700;
        font-size: 1.02rem;
        color: #f3f4f6;
    }
    .file-meta {
        font-size: 0.8rem;
        color: #9ca3af;
        margin-top: 0.15rem;
    }
    .badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
        background: rgba(99, 102, 241, 0.15);
        color: #a5b4fc;
        border: 1px solid rgba(99, 102, 241, 0.3);
    }

    .section-label {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #a5b4fc;
        margin-bottom: 0.5rem;
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid #2a2d3d;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: #6366f1;
        color: #a5b4fc;
    }
    div[data-testid="stFormSubmitButton"] > button,
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        border: none;
        color: white;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #1a1d2b;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #2a2d3d;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        font-weight: 600;
        color: #9ca3af;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
    }

    .stTextInput input, .stFileUploader {
        border-radius: 10px !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

FILE_ICONS = {
    "pdf": "📕",
    "doc": "📘",
    "docx": "📘",
    "txt": "📄",
    "csv": "📊",
    "xlsx": "📊",
    "xls": "📊",
    "png": "🖼️",
    "jpg": "🖼️",
    "jpeg": "🖼️",
    "gif": "🖼️",
    "svg": "🖼️",
    "mp4": "🎬",
    "mov": "🎬",
    "avi": "🎬",
    "mp3": "🎵",
    "wav": "🎵",
    "zip": "🗜️",
    "rar": "🗜️",
    "7z": "🗜️",
    "py": "🐍",
    "js": "📜",
    "json": "🧾",
    "html": "🌐",
    "css": "🎨",
}


def get_icon(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return FILE_ICONS.get(ext, "📁")


def format_size(size_bytes):
    try:
        size_bytes = float(size_bytes)
    except (TypeError, ValueError):
        return str(size_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


st.markdown(
    """
<div class="hero">
    <h1>📦 Supabase File Manager</h1>
    <p>Upload, browse, and manage your files — backed by Supabase Storage & Postgres.</p>
</div>
""",
    unsafe_allow_html=True,
)

tab_upload, tab_browse, tab_manage = st.tabs(
    ["⬆️ Upload", "🗂️ Browse Files", "⚙️ Manage"]
)

with tab_upload:
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown(
            '<div class="section-label">Upload a new file</div>', unsafe_allow_html=True
        )
        uploaded_by = st.text_input(
            "Your username", key="upload_user", placeholder="e.g. john_doe"
        )
        uploaded_file = st.file_uploader("Choose a file", key="upload_file")

        if uploaded_file is not None:
            st.markdown(
                f"""
            <div class="file-card">
                <span class="file-name">{get_icon(uploaded_file.name)} {uploaded_file.name}</span>
                <div class="file-meta">{format_size(uploaded_file.size)} • ready to upload</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        if st.button("🚀 Upload File", type="primary", use_container_width=True):
            if not uploaded_by or not uploaded_file:
                st.warning("Please provide a username and select a file.")
            else:
                with st.spinner("Uploading..."):
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix="_" + uploaded_file.name
                    ) as tmp:
                        tmp.write(uploaded_file.getbuffer())
                        tmp_path = tmp.name

                    try:
                        record = file_service.create_file(tmp_path, uploaded_by)
                        st.success(
                            f"✅ Uploaded successfully. Record id: `{record['id']}`"
                        )
                        st.balloons()
                    except Exception as e:
                        st.error(f"❌ Upload failed: {e}")
                    finally:
                        os.remove(tmp_path)

    with col_right:
        st.markdown('<div class="section-label">Tips</div>', unsafe_allow_html=True)
        st.markdown(
            """
        <div class="stat-card" style="text-align:left;">
            <div class="file-meta">
                • Use a consistent username to track your files<br><br>
                • Files are validated before upload<br><br>
                • Large files may take longer to process
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

with tab_browse:
    st.markdown(
        '<div class="section-label">Browse uploaded files</div>', unsafe_allow_html=True
    )

    col_filter, col_btn = st.columns([3, 1])
    with col_filter:
        filter_user = st.text_input(
            "Filter by username (optional)",
            key="browse_user",
            placeholder="Leave empty to see all files",
        )
    with col_btn:
        st.write("")
        st.write("")
        refresh_clicked = st.button("🔄 Refresh list", use_container_width=True)

    if refresh_clicked:
        with st.spinner("Loading files..."):
            st.session_state["files"] = file_service.list_files(filter_user or None)

    files = st.session_state.get("files", [])

    if files:
        total_size = 0
        for f in files:
            try:
                total_size += float(f.get("file_size", 0))
            except (TypeError, ValueError):
                pass

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f"""
            <div class="stat-card">
                <div class="stat-value">{len(files)}</div>
                <div class="stat-label">Total Files</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""
            <div class="stat-card">
                <div class="stat-value">{format_size(total_size)}</div>
                <div class="stat-label">Total Size</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with c3:
            unique_users = len(set(f.get("uploaded_by", "") for f in files))
            st.markdown(
                f"""
            <div class="stat-card">
                <div class="stat-value">{unique_users}</div>
                <div class="stat-label">Contributors</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.write("")

    if not files:
        st.info("📭 No files loaded yet. Click 'Refresh list' to fetch files.")
    else:
        for f in files:
            icon = get_icon(f["filename"])
            with st.expander(f"{icon}  {f['filename']}  —  {f['uploaded_by']}"):
                st.markdown(
                    f"""
                <div class="file-card">
                    <span class="badge">ID: {f['id']}</span>
                    <div class="file-meta" style="margin-top:0.6rem;">
                        📦 <b>Size:</b> {format_size(f['file_size'])}<br>
                        🏷️ <b>Type:</b> {f['file_type']}<br>
                        🕒 <b>Uploaded:</b> {f['created_at']}
                    </div>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                if st.button("⬇️ Prepare Download", key=f"download_{f['id']}"):
                    with st.spinner("Preparing file..."):
                        with tempfile.TemporaryDirectory() as tmp_dir:
                            dest_path = os.path.join(tmp_dir, f["filename"])
                            file_service.read_file(f["id"], dest_path)
                            with open(dest_path, "rb") as file_data:
                                st.download_button(
                                    label="💾 Save file",
                                    data=file_data.read(),
                                    file_name=f["filename"],
                                    key=f"save_{f['id']}",
                                )

with tab_manage:
    st.markdown(
        '<div class="section-label">Update or delete a file</div>',
        unsafe_allow_html=True,
    )
    record_id = st.text_input(
        "Record id", placeholder="Paste the file's record ID here"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            '<div class="section-label">✏️ Update Metadata</div>',
            unsafe_allow_html=True,
        )
        new_filename = st.text_input("New filename")
        if st.button("Update filename", use_container_width=True):
            if not record_id or not new_filename:
                st.warning("Provide both record id and new filename.")
            else:
                try:
                    updated = file_service.update_file(record_id, filename=new_filename)
                    st.success(f"✅ Updated: {updated}")
                except Exception as e:
                    st.error(f"❌ Update failed: {e}")

        st.markdown(
            '<div class="section-label" style="margin-top:1.2rem;">🔁 Replace File Content</div>',
            unsafe_allow_html=True,
        )
        replacement_file = st.file_uploader(
            "New file to replace with", key="replace_uploader"
        )
        if st.button("Replace file", use_container_width=True):
            if not record_id or not replacement_file:
                st.warning("Provide record id and select a replacement file.")
            else:
                with st.spinner("Replacing file..."):
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix="_" + replacement_file.name
                    ) as tmp:
                        tmp.write(replacement_file.getbuffer())
                        tmp_path = tmp.name

                    try:
                        updated = file_service.update_file(
                            record_id, new_local_path=tmp_path
                        )
                        st.success(f"✅ File replaced: {updated}")
                    except Exception as e:
                        st.error(f"❌ Replace failed: {e}")
                    finally:
                        os.remove(tmp_path)

    with col2:
        st.markdown(
            '<div class="section-label">🗑️ Delete File</div>', unsafe_allow_html=True
        )
        st.markdown(
            """
        <div class="file-card" style="border-color:#7f1d1d;">
            <div class="file-meta">⚠️ This action is permanent and cannot be undone. The file and its metadata will be removed.</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("🗑️ Delete", type="primary", use_container_width=True):
            if not record_id:
                st.warning("Provide a record id.")
            else:
                try:
                    file_service.delete_file(record_id)
                    st.success("✅ File deleted.")
                except Exception as e:
                    st.error(f"❌ Delete failed: {e}")
