#!/usr/bin/env python3
import os
import sys
import mimetypes

sys.path.insert(0, '/home/coraje/.hermes/skills/productivity/google-workspace/scripts')
from google_api import build_service

LOCAL_ROOT = os.path.expanduser('~/brainto')
DRIVE_ROOT_FOLDER_NAME = 'Brainto'
EXCLUDE_DIRS = {
    '.git', '__pycache__', '.pytest_cache', '.obsidian', 
    '.Trash-1000', 'Trash', '.venv', 'venv', 'env', 
    'node_modules', 'vendor', 'dist', 'build', 'target'
}

EXCLUDE_EXTENSIONS = {
    '.pyc', '.pyo', '.pyd', '.onnx', '.bin', '.safetensors', 
    '.mp4', '.mkv', '.zip', '.tar', '.gz', '.rar', '.7z'
}
EXCLUDE_FILES = {'.DS_Store', 'Thumbs.db', 'sync_gdrive.py'}

def get_or_create_folder(service, name, parent_id=None):
    query = f"name = '{name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    if parent_id:
        query += f" and '{parent_id}' in parents"
    else:
        query += " and 'root' in parents"
    
    response = service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
    files = response.get('files', [])
    if files:
        return files[0]['id']
    
    print(f"📁 Creando carpeta en Drive: {name}")
    file_metadata = {
        'name': name,
        'mimeType': 'application/vnd.google-apps.folder'
    }
    if parent_id:
        file_metadata['parents'] = [parent_id]
        
    folder = service.files().create(body=file_metadata, fields='id').execute()
    return folder.get('id')

def list_drive_files_in_folder(service, folder_id):
    query = f"'{folder_id}' in parents and trashed = false"
    page_token = None
    files_map = {}
    while True:
        response = service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name, mimeType)',
            pageToken=page_token
        ).execute()
        for f in response.get('files', []):
            files_map[f['name']] = {'id': f['id'], 'mimeType': f['mimeType']}
        page_token = response.get('nextPageToken', None)
        if not page_token:
            break
    return files_map

def upload_file_if_not_exists(service, local_path, file_name, parent_id, existing_files):
    from googleapiclient.http import MediaFileUpload
    
    _, ext = os.path.splitext(file_name)
    if ext.lower() in EXCLUDE_EXTENSIONS:
        return None

    if file_name in existing_files:
        # Ya existe en Drive, omitir para sincronización rápida
        return existing_files[file_name]['id']
        
    mime_type, _ = mimetypes.guess_type(local_path)
    if mime_type is None:
        mime_type = 'application/octet-stream'
        
    media = MediaFileUpload(local_path, mimetype=mime_type, resumable=False)
    file_metadata = {
        'name': file_name,
        'parents': [parent_id]
    }
    created = service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id'
    ).execute()
    print(f"📄 Subido nuevo: {file_name}")
    return created.get('id')

def sync_directory(service, local_dir, drive_parent_id):
    existing_files = list_drive_files_in_folder(service, drive_parent_id)
    
    local_items = os.listdir(local_dir)
    for item in local_items:
        if item in EXCLUDE_DIRS or item in EXCLUDE_FILES:
            continue
            
        local_path = os.path.join(local_dir, item)
        
        if os.path.isdir(local_path):
            sub_drive_id = get_or_create_folder(service, item, drive_parent_id)
            sync_directory(service, local_path, sub_drive_id)
        elif os.path.isfile(local_path):
            upload_file_if_not_exists(service, local_path, item, drive_parent_id, existing_files)

def main():
    print("🚀 Iniciando sincronización de ~/brainto con Google Drive (modo rápido)...")
    service = build_service('drive', 'v3')
    
    root_folder_id = get_or_create_folder(service, DRIVE_ROOT_FOLDER_NAME)
    print(f"📂 Carpeta raíz en Drive '{DRIVE_ROOT_FOLDER_NAME}' ID: {root_folder_id}")
    
    sync_directory(service, LOCAL_ROOT, root_folder_id)
    print("✅ ¡Sincronización con Google Drive completada exitosamente!")

if __name__ == '__main__':
    main()
