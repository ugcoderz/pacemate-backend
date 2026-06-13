import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
import io
from google import genai
from google.genai import types

# 1. Initialize the Web Server
app = FastAPI(title="EduTech Story AI API")
# --- ADD THIS ENTIRE BLOCK RIGHT HERE ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows any device or website to talk to your backend
    allow_credentials=True,
    allow_methods=["*"],  # Allows all actions (like POST requests)
    allow_headers=["*"],
)
# ----------------------------------------

# Your existing routes (@app.post("/upload-pdf") etc.) continue below...
# CRITICAL FOR HACKATHONS: This allows your frontend teammate's website 
# to talk to your backend server without getting blocked by browser security.
# CRITICAL FOR HACKATHONS: This allows your frontend teammate's website 
# to talk to your backend server without getting blocked by browser security.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allows any website to connect
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Initialize the Gemini AI Client
client = genai.Client()

def generate_story_from_text(extracted_text: str) -> str:
    """Sends the raw PDF text to Gemini to turn into a story."""
    system_instruction = (
        "You are an amazing, friendly educational game designer. Your job is to take the provided study materials "
        "and turn them into a fun, easy-to-understand, narrative-driven text adventure story for students.\n\n"
        "RULES:\n"
        "1. Use simple, clear language. Avoid overly complex words or confusing sci-fi jargon. Keep sentences punchy and exciting.\n"
        "2. Create an immersive but simple setting (like a space rescue, an island mystery, or a superhero training camp).\n"
        "3. Explain the core educational facts or formulas in simple, conversational terms before giving the challenge.\n"
        "4. At the very end of the chapter, present a fun multiple-choice question (Options A, B, and C) "
        "that tests the user on a basic fact from the story."
    )
    
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.7,
    )
    
    prompt = f"Here is the study material to transform into Chapter 1:\n\n{extracted_text}"
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=config
    )
    return response.text

# 3. Create the API Endpoint (The digital bridge)
@app.post("/upload-pdf")
async def upload_pdf_and_get_story(file: UploadFile = File(...)):
    """
    This is the exact URL endpoint your website teammate will connect to.
    It receives a PDF file, extracts the text, and returns the AI story JSON data.
    """
    # Safety check: ensure the user actually uploaded a PDF
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF document.")
        
    try:
        # Read the raw binary data of the uploaded file
        pdf_bytes = await file.read()
        
        # Open and parse the PDF text using pypdf
        pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
        extracted_text = ""
        
        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                extracted_text += text + "\n"
                
        # Make sure we actually found text inside the PDF
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="The uploaded PDF appears to be empty or an unreadable image scan.")
            
        # Send the extracted text to our Gemini function
        story_result = generate_story_from_text(extracted_text)
        
        # Return the final story back to the website as a nice JSON package
        return {"success": True, "story": story_result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Error: {str(e)}")

# A simple home route just to check if the server is alive
@app.get("/")
def home():
    return {"message": "The EduTech AI Server is up and running smoothly!"}
