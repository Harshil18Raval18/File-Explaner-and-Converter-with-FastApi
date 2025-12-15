import io
import os
import json
import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
# --- 1. CONFIGURATION ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash') 
#model = genai.GenerativeModel('gemini-1.5-flash-001')

app = FastAPI()

@app.get("/")
def home():
    return {"message": "FastAPI Server is Running!"}

@app.post("/process-file")
async def process_file(file: UploadFile = File(...)):
    # --- 2. VALIDATE FILE TYPE ---
    filename = file.filename.lower()
    if not (filename.endswith('.csv') or filename.endswith('.xlsx')):
        raise HTTPException(status_code=400, detail="Invalid file type. Only CSV and Excel allowed.")

    try:
        # --- 3. READ DATA WITH PANDAS ---
        contents = await file.read()
        
        if filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))

        # --- 4. CONVERT TO JSON ---
        json_str = df.to_json(orient='records') 
        json_data = json.loads(json_str)

        # --- 5. ASK GOOGLE GEMINI ---
        data_preview = str(json_data[:10]) 
        
        prompt = f"""
        I have converted a file to JSON. Here is a preview of the data:
        {data_preview}
        
        Please provide:
        1. A summary of what this data represents.
        2. Key insights based on the columns available.
        """
        
        response = model.generate_content(prompt)

        return {
            "status": "success",
            "filename": filename,
            "total_rows": len(json_data),
            "ai_summary": response.text,
            "data": json_data  # This is the transformed JSON
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}