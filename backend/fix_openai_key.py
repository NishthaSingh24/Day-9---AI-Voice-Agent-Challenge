import os

file_path = '.env.local'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    new_lines = []
    for line in lines:
        if line.strip().startswith("OPENAI_KEY="):
            # Rename OPENAI_KEY to OPENAI_API_KEY
            new_lines.append(line.replace("OPENAI_KEY=", "OPENAI_API_KEY="))
        else:
            new_lines.append(line)
            
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
        
    print("Successfully renamed OPENAI_KEY to OPENAI_API_KEY")
    
except Exception as e:
    print(f"Error updating file: {e}")
