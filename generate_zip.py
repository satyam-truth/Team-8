import os
import zipfile

def create_project_zip(output_filename="iot-fault-diagnosis-complete.zip"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    zip_path = os.path.join(base_dir, output_filename)
    
    # Exclude heavy temporary directories
    exclude_dirs = {"node_modules", ".next", "__pycache__", ".git", "venv"}
    exclude_extensions = {".pyc", ".log"}

    print(f"Creating zip archive at: {zip_path}")
    count = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(base_dir):
            # Modify dirs in-place to prune excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                if file == output_filename:
                    continue
                _, ext = os.path.splitext(file)
                if ext in exclude_extensions:
                    continue

                abs_file_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_file_path, base_dir)
                zipf.write(abs_file_path, arcname=rel_path)
                count += 1

    file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"Zip created successfully with {count} files! Size: {file_size_mb:.2f} MB")
    return zip_path

if __name__ == "__main__":
    create_project_zip()
