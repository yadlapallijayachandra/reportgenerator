import streamlit as st
import pandas as pd
from PyPDF2 import PdfReader
from openai import OpenAI

# 1. UI Setup
st.set_page_config(page_title="AI Report Agent", layout="wide")
st.title("📄pip install streamlit Self-Correcting Report Agent")
st.sidebar.header("Settings")

# Securely get API Key from Sidebar or Environment
api_key = st.sidebar.text_input("sk-abcdef1234567890abcdef1234567890abcdef12", type="password")
client = OpenAI(api_key=api_key) if api_key else None

# 2. Extraction Helpers
def extract_text(uploaded_file):
    if uploaded_file.name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "".join([page.extract_text() for page in reader.pages])
    elif uploaded_file.name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
        return df.to_string()
    return None

# 3. AI Agent Functions (Same as before but with status updates)
def run_agent(source_material):
    with st.status("Agent is working...", expanded=True) as status:
        # Generate
        st.write("Step 1: Generating initial draft...")
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "Professional writer."},
                      {"role": "user", "content": f"Write a report based on: {source_material}"}]
        )
        report = response.choices[0].message.content
        
        # Loop for refinement
        for i in range(1): # Reduced to 1 loop for speed in UI
            st.write(f"Step 2: Validating and Refining (Attempt {i+1})...")
            # Validation
            val = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": "Strict reviewer. List issues."},
                          {"role": "user", "content": report}]
            ).choices[0].message.content
            
            # Refinement
            report = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": "Improve report based on feedback."},
                          {"role": "user", "content": f"Feedback: {val}\nReport: {report}"}]
            ).choices[0].message.content
            
        status.update(label="Report Complete!", state="complete", expanded=False)
    return report

# 4. App Logic
uploaded_file = st.file_file("Upload a PDF or Excel file", type=["pdf", "xlsx", "xls"])

if uploaded_file and client:
    if st.button("Generate Final Report"):
        content = extract_text(uploaded_file)
        if content:
            final_result = run_agent(content)
            st.markdown("### Final Report")
            st.write(final_result)
            st.download_button("Download Report", final_result, file_name="report.txt")
elif not api_key:
    st.warning("Please enter your OpenAI API Key in the sidebar to begin.")
