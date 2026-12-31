from fastapi import UploadFile

UPLOAD_DIR = "./uploads"

# Construct the full file path for a given filename in the UPLOAD_DIR.
def get_file_path(filename: str) -> str:
    """Construct the full file path for a given filename in the UPLOAD_DIR."""
    return f"{UPLOAD_DIR}/{filename}"

# Save the uploaded file to the specified destination path.
def save_uploaded_file(upload_file: UploadFile) -> str:
    """Save the uploaded file to the UPLOAD_DIR."""
    if upload_file.filename is None:
        raise ValueError("Uploaded file must have a filename.")
    
    destination_path = get_file_path(upload_file.filename)

    with open(destination_path, "wb") as buffer:
        buffer.write(upload_file.file.read())

    return destination_path
