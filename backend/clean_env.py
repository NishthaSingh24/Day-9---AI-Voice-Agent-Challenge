import os

file_path = '.env.local'

try:
    with open(file_path, 'rb') as f:
        content = f.read()
    
    # Remove null bytes
    clean_content = content.replace(b'\x00', b'')
    
    # Decode and re-encode to ensure valid text
    text_content = clean_content.decode('utf-8', errors='ignore').strip()
    
    # Ensure GROQ_API_KEY is present and correct (in case the append was messy)
    lines = text_content.splitlines()
    cleaned_lines = []
    groq_key = "GROQ_API_KEY=your_groq_api_key_here"
    groq_found = False
    
    for line in lines:
        if line.strip().startswith("GROQ_API_KEY="):
            cleaned_lines.append(groq_key)
            groq_found = True
        elif line.strip():
            cleaned_lines.append(line.strip())
            
    if not groq_found:
        cleaned_lines.append(groq_key)
        
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(cleaned_lines))
        
    print("Successfully cleaned .env.local")
    
except Exception as e:
    print(f"Error cleaning file: {e}")
