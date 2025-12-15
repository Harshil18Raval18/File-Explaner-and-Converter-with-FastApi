import streamlit as st
import requests

# --- CONFIGURATION ---
# This points to your local FastAPI server
FASTAPI_URL = "http://127.0.0.1:8000/process-file"

st.set_page_config(page_title="AI File Converter", layout="wide")
st.title("File Converter and Explaner")

st.markdown("Upload a **.csv** or **.xlsx** file. The system will convert it to JSON and analyze it using Google AI.")

# 1. FILE UPLOADER 
uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx'])

if uploaded_file and st.button("🚀 Process File"):
    
    with st.spinner("Processing..."):
        try:
            # 2. PREPARE FILE FOR API
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}

            # 3. SEND TO FASTAPI
            response = requests.post(FASTAPI_URL, files=files)

            if response.status_code == 200:
                result = response.json()
                
                if result.get("status") == "error":
                    st.error(f"❌ Error: {result.get('message')}")
                else:
                    st.success("✅ Conversion Successful!")

                    # Create two tabs for cleaner viewing
                    tab1, tab2 = st.tabs([" AI Analysis ", " JSON Output "])

                    with tab1:
                        st.subheader("File Insights")
                        st.write(result.get("ai_summary"))
                    
                    with tab2:
                        st.subheader("Converted JSON Data")
                        st.write(f"Total Rows: {result.get('total_rows')}")
                        st.json(result.get("data"))

            else:
                st.error(f"Server Error {response.status_code}: {response.text}")

        except requests.exceptions.ConnectionError:
            st.error("❌ Could not connect to the backend. Make sure `uvicorn main:app` is running.")