# AAU FastAPI Assistant

## Project Description
This project is an **AI-powered assistant for Addis Ababa University (AAU)**.  
It allows users to ask questions about AAU policies, handbooks, and strategic plans, and retrieves answers from provided documents. The assistant uses a combination of **FastAPI for the backend**, **Streamlit for the frontend**, and **Groq API** for AI-based query expansion and response generation.  

### Features
- Retrieve information from AAU PDF documents (`docs/`) using embeddings.  
- Summarize document content in a concise, readable format.  
- Keep conversation memory for follow-up questions.  
- Clean source references with file names and page numbers.  

---

## Technologies Used
- **Backend:** [FastAPI](https://fastapi.tiangolo.com/)  
- **Frontend:** [Streamlit](https://streamlit.io/)  
- **Vector Database:** [Chroma](https://www.trychroma.com/)  
- **Embeddings:** [HuggingFace sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)  
- **AI Model:** [ChatGroq API](https://www.groq.ai/) (requires `GROQ_API_KEY`)  
- **Document Loaders:** PDF & Text loaders via LangChain Community  
- **Python Environment:** `venv`  

---

## Project Structure

```text id="qnct26"
Project/
├─ docs/                # PDF documents for AAU
├─ shared starter/      # Core Python backend code
│   ├─ app.py
│   ├─ chat.py
│   └─ .gitignore
├─ requirements.txt     # Python dependencies
├─ venv/                # Local virtual environment (not uploaded)

# Setup Instructions

## 1. Clone the repo

- git clone https://github.com/ISHUBTEAM/Team_1.git
- cd Team_1

## 2. Create and activate a virtual environment

- python -m venv venv
- venv\Scripts\activate    # Windows
### OR
- source venv/bin/activate # Mac/Linux

## 3. Install dependencies

- pip install -r requirements.txt

## 4. Setup environment variables

- Create a .env file in shared starter/ and add your Groq API key:

- GROQ_API_KEY=your_groq_api_key_here

## 5. Run the backend

- uvicorn shared_starter.app:app --reload

- The backend API will start, typically at http://127.0.0.1:8000.

## 6. Run the frontend (Streamlit)

- streamlit run shared_starter/frontend.py

- Replace frontend.py with your Streamlit script if named differently.

- The app should open in your browser.

---

# How to Use

- Open the Streamlit frontend in your browser.

- Ask questions related to AAU documents.

- The assistant will retrieve answers, summarize relevant sections, and show the source PDF and page number.