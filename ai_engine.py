import os
from google import genai
from google.genai import types

# 1. Initialize the Gemini Client
# It will automatically look for an environment variable named GEMINI_API_KEY
client = genai.Client()

def convert_study_material_to_story(sample_ppt_notes: str, extracted_text: str = "") -> str:
    """
    Takes textbook/PPT text and forces Gemini to output a narrative text adventure.
    """
    
    # 2. Craft the ultimate educational game developer persona
    system_instruction = (
        "You are an elite educational game designer. Your task is to take dry study materials, "
        "PPT slides, or notes, and translate the core facts, concepts, and formulas into a "
        "captivating, narrative-driven text adventure story.\n\n"
        "RULES:\n"
        "1. Create an immersive setting (e.g., sci-fi space mission, ancient fantasy quest, or detective mystery).\n"
        "2. The protagonist MUST face a problem where they can only succeed if they understand and apply "
        "the educational concepts hidden in the text.\n"
        "3. Keep the text engaging, punchy, and atmospheric. Do not just copy-paste paragraphs.\n"
        "4. At the direct end of the chapter, present a multiple-choice challenge (Options A, B, and C) "
        "that tests the user on a specific fact or concept from the material to see if they can advance."
    )
    
    # 3. Configure the AI's settings
    # We use gemini-2.5-flash because it is lightning-fast and perfect for text generation
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.7, # Adds a touch of creative flair to the story
    )
    
    prompt = f"Here is the study material to transform into Chapter 1:\n\n{sample_ppt_notes}\n\nAdditional context: {extracted_text}"
    
    print("🔮 Weaving the educational narrative...")
    
    # 4. Call the Gemini API
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=config
    )
    
    return response.text

# --- QUICK TEST CHAIR ---
# This part only runs if you run this file directly to make sure your API key works!
if __name__ == "__main__":
    # Fake study data to test if the AI responds correctly
    sample_ppt_notes = """
    Topic: Photosynthesis
    - Definition: Process used by plants to convert light energy into chemical energy.
    - Core Equation: 6CO2 + 6H2O + Light Energy -> C6H12O6 + 6O2
    - Chloroplasts: The organelles where photosynthesis happens, containing chlorophyll which absorbs blue and red light.
    """
    
    # Run the function
    generated_adventure = convert_study_material_to_story(sample_ppt_notes, "")
    
    print("\n--- AI GENERATED STORY RESULT ---\n")
    print(generated_adventure)
