
def classify_file(extension):
    """
    Identify a file category based on its extension.
    """

    file_categories = {
        "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".ppt", ".pptx", ".csv"],
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
        "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv"],
        "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg"],
        "Code": [".py", ".java", ".c", ".cpp", ".html", ".css", ".js", ".sql"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"]
    }

    for category, extensions in file_categories.items():
        if extension.lower() in extensions:
            return category

    return "Others"
