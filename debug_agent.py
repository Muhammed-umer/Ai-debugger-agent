import os
import sys
from huggingface_hub import InferenceClient
from config import HF_TOKEN, MODEL_ID

# Initialize the client
client = InferenceClient(api_key=HF_TOKEN)

def get_language_from_extension(file_path):
    """Identifies the programming language based on file extension."""
    ext = os.path.splitext(file_path)[1].lower()
    mapping = {
        '.py': 'Python',
        '.java': 'Java',
        '.cpp': 'C++',
        '.js': 'JavaScript',
        '.c': 'C',
        '.ts': 'TypeScript'
    }
    return mapping.get(ext, "Programming Language")

def modify_and_debug(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return

    # 1. Read the input file
    with open(file_path, 'r') as f:
        original_code = f.read()

    language = get_language_from_extension(file_path)
    print(f"Detected language: {language}")
    print(f"Analyzing and fixing {file_path}...")

    # 2. Prepare the debugging prompt
    # Instruction to return ONLY the code is critical to avoid corrupting the file
    prompt = (
        f"You are an automated code repair agent. "
        f"The following is a {language} file that has bugs or needs improvement. "
        f"Please rewrite the entire file correctly. "
        f"IMPORTANT: Output ONLY the source code. "
        f"No explanations, no markdown code blocks (```), and no conversation.\n\n"
        f"SOURCE CODE:\n{original_code}"
    )

    # 3. Call the Hugging Face API
    try:
        response = client.chat.completions.create(
            model=MODEL_ID,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2500,
            stream=False
        )
        
        fixed_code = response.choices[0].message.content

        # 4. Overwrite the existing file
        with open(file_path, 'w') as f:
            f.write(fixed_code)

        print(f"Successfully modified {file_path} with the debugged version.")
    
    except Exception as e:
        print(f"An error occurred during the API call: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python debug_agent.py <path_to_file>")
    else:
        # It is good practice to keep a backup while testing
        target_file = sys.argv[1]
        modify_and_debug(target_file)