import os
import pandas as pd

def scan_entire_file_for_peaks(file_path):
    # Check if the file exists before running
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}. Please check your path!")
        return

    # Load the dataset (skipinitialspace handles any hidden spaces in column names)
    df = pd.read_csv(file_path, skipinitialspace=True)
    
    print(f"==========================================")
    print(f" RUNNING FORENSICS ON: {os.path.basename(file_path)}")
    print(f"==========================================")
    print(f"Total Timeline Checked: {len(df)} minutes/rows\n")
    
    # Sort the entire file by the highest max_as_path_length to find the anomaly peak
    peak_row = df.sort_values(by="max_as_path_length", ascending=False).head(1)
    
    print(f"   🚨 CRITICAL PEAK DETECTED AT TIMESTAMP: {peak_row['time'].values[0]} 🚨")
    print(f"--------------------------------------------------")
    
    # Loop through and print every single column for that peak moment
    for column in df.columns:
        # Skip printing the time again since we printed it in the header
        if column == "time":
            continue
        value = peak_row[column].values[0]
        print(f" 👉 {column}: {value}")
        
    print(f"==========================================\n")

# Run the scanner (Make sure the filename matches your renamed file exactly)
scan_entire_file_for_peaks("../data/raw/AS9121-RTL.ris.rrc05.updates.csv")