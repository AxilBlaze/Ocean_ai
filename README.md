# Autonomous QA Agent

An intelligent, autonomous QA agent capable of constructing a "testing brain" from project documentation. The system ingests support documents (product specs, UI guides) and target HTML to generate comprehensive test plans and executable Selenium scripts.

## Features

*   **Knowledge Base Ingestion**: Upload PDF, Markdown, TXT, and HTML files to build a vector database (ChromaDB).
*   **Test Case Generation**: Uses RAG (Retrieval-Augmented Generation) to create detailed test plans grounded in your documentation.
*   **Selenium Script Generation**: Automatically writes Python Selenium scripts for specific test cases, using the actual HTML structure of your target app.
*   **Modular Architecture**: Built with a FastAPI backend and a Streamlit frontend.

## Project Structure

*   `app.py`: Streamlit frontend interface.
*   `api.py`: FastAPI backend handling logic and state.
*   `ingest.py`: Logic for document loading, chunking, and vector storage.
*   `qa_agent.py`: Core logic for Test Case and Script generation using LangChain.
*   `assets/`: Contains the target web project and support documents.

## Setup Instructions

### Prerequisites

*   Python 3.9+
*   OpenAI API Key

### Installation

1.  **Clone the repository** (or ensure you are in the project directory).
2.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```
3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run

You need to run the Backend and Frontend in separate terminals.

### 1. Start the Backend (FastAPI)
```bash
uvicorn api:app --reload --port 8000
```
The API will be available at `http://localhost:8000`.

### 2. Start the Frontend (Streamlit)
Open a new terminal, activate the environment, and run:
```bash
streamlit run app.py
```
The UI will open in your browser (usually at `http://localhost:8501`).

## Usage Guide

1.  **Configuration**:
    *   Enter your **OpenAI API Key** in the Streamlit sidebar.

2.  **Phase 1: Ingestion**:
    *   Go to the **Ingestion** tab.
    *   **Knowledge Base**: Upload `assets/product_specs.md`, `assets/ui_ux_guide.txt`, and `assets/api_endpoints.json`. Click "Build Knowledge Base".
    *   **Target Application**: Upload `assets/checkout.html`.

3.  **Phase 2: Test Planning**:
    *   Go to the **Test Planning** tab.
    *   Enter a prompt, e.g., *"Generate negative test cases for the discount code functionality."*
    *   Review the generated test plan. Note the citations to `product_specs.md`.

4.  **Phase 3: Script Generation**:
    *   Go to the **Script Gen** tab.
    *   Copy a specific test case from the plan (or select it if available).
    *   Click "Generate Script".
    *   Copy the generated Python code and run it locally to test the `checkout.html`.

## Support Documents

*   **`checkout.html`**: The target single-page application for testing.
*   **`product_specs.md`**: Defines business rules (Discounts, Shipping, Limits).
*   **`ui_ux_guide.txt`**: Defines UI colors, error states, and accessibility rules.
*   **`api_endpoints.json`**: Mock API definition for backend validation.
