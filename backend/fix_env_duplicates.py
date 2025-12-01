import os

file_path = '.env.local'
target_key = "GROQ_API_KEY"
correct_value = "your_groq_api_key_here"

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    cleaned_lines = []
    key_found = False
    
    for line in lines:
        if line.strip().startswith(f"{target_key}="):
            continue # Skip existing keys
        cleaned_lines.append(line)
    
    # Ensure the file ends with a newline before appending
    if cleaned_lines and not cleaned_lines[-1].endswith('\n'):
        cleaned_lines[-1] += '\n'
        
    cleaned_lines.append(f"{target_key}={correct_value}\n")
        
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(cleaned_lines)
        
    print(f"Successfully fixed duplicates for {target_key}")
    
except Exception as e:
    print(f"Error fixing file: {e}")
