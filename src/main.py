import os
import certifi
import ssl
import io
import json

# --- SSL CERTIFICATE PATCH ---
# This fixes the 'SSL: CERTIFICATE_VERIFY_FAILED' error on Windows
os.environ['SSL_CERT_FILE'] = certifi.where()
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context
# -----------------------------

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pypdf
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

app = FastAPI()

# Configure CORS so your React app (usually port 5173) can talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, replace "*" with your specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Groq LLM
# Ensure you have the GROQ_API_KEY environment variable set
llm = ChatGroq(
    temperature=0,
    model_name="llama3-70b-8192",
    api_key=os.getenv("GROQ_API_KEY", "your_groq_api_key_here") 
)

@app.get("/")
def health_check():
    return {"status": "online", "message": "Resume Analyser API is running"}

@app.post("/analyze")
async def analyze_resume(file: UploadFile = File(...)):
    # 1. Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    try:
        # 2. Read PDF Content
        pdf_content = await file.read()
        pdf_reader = pypdf.PdfReader(io.BytesIO(pdf_content))
        
        extracted_text = ""
        for page in pdf_reader.pages:
            content = page.extract_text()
            if content:
                extracted_text += content

        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF.")

        # 3. Prepare AI Prompt
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", "You are an expert ATS (Applicant Tracking System) optimizer. "
                       "Analyze the resume text provided and return a JSON object containing: "
                       "1. overall_score (0-100), 2. key_strengths (list), "
                       "3. areas_for_improvement (list), 4. keyword_suggestions (list)."),
            ("user", "{resume_text}")
        ])

        # 4. Invoke Groq AI
        chain = prompt_template | llm
        response = chain.invoke({"resume_text": extracted_text})

        # 5. Clean and return response
        # Sometimes LLMs return markdown blocks, we strip them if necessary
        content = response.content.replace("```json", "").replace("```", "").strip()
        return json.loads(content)

    except Exception as e:
        print(f"Error during analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)