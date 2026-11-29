from pathlib import Path

def batch_rename_extensions(target_directory):
    # Convert the string path to a Path object
    dir_path = Path("../data/raw")
    
    # Check if the directory actually exists
    if not dir_path.exists() or not dir_path.is_dir():
        print(f"Error: The directory '{target_directory}' does not exist.")
        return
    # Find all files ending with .features
    # Use dir_path.rglob('*.features') instead if you want to search subfolders too!
    files_to_rename = list(dir_path.glob('*.features'))
    if not files_to_rename:
        print("No .features files found in this directory.")
        return

    print(f"Found {len(files_to_rename)} files to rename...\n")
    # Loop through and rename each file
    for file_path in files_to_rename:
        # with_suffix replaces the old extension with the new one
        new_file_path = file_path.with_suffix('.csv')
        
        # Rename the file on the disk
        file_path.rename(new_file_path)
        print(f"Renamed: {file_path.name} -> {new_file_path.name}")

    print("\nExtension change complete!")

# --- How to use it ---
# Replace this with the path to your actual folder
folder_path = "./your_folder_here" 
batch_rename_extensions(folder_path)