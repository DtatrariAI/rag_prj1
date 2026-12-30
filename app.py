import streamlit as st
import requests

API = "http://localhost:8000"

st.title("Chat with your PDF")

file = st.file_uploader("Upload you PDF",type="pdf")

if file and st.button("Index"):
    r = requests.post(f"{API}/upload",files={"file": (file.name, file.getvalue(), "application/pdf")})
    r.raise_for_status()

    st.success(r.json()['message'])

question = st.text_input("Ask a question")
if question:
    r = requests.post(f"{API}/ask", json={"question": question})
    r.raise_for_status()
    result = r.json()
    st.write(result["answer"])
    for s in result["sources"]:
        st.caption(f"{s['file']}, page {s['page']}")