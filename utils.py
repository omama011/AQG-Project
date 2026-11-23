import uuid

def generate_unique_filename(original_filename):
    extension = original_filename.split(".")[-1].lower()
    return f"{uuid.uuid4()}.{extension}"