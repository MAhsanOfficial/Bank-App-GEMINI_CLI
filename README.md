# Professional Bank Application

This is a simple bank application built with FastAPI and Streamlit, using an in-memory dictionary for user storage.

## Features

-   **JWT Token Authentication:** Secure your transactions with JSON Web Tokens.
-   **Streamlit UI:** A colorful and professional user interface for a seamless banking experience.
-   **Core Banking Operations:** Deposit and transfer funds with ease.

## Project Structure

-   `main.py`: The FastAPI backend with JWT authentication.
-   `streamlit_app.py`: The Streamlit frontend for the user interface.
-   `requirements.txt`: The project dependencies.
-   `.streamlit/config.toml`: The custom theme for the Streamlit app.
-   `static/style.css`: The custom CSS for the Streamlit app.

## Setup and Run

1.  **Clone the repository (if applicable):**
    ```bash
    # git clone <repository-url>
    # cd <repository-directory>
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    ```

3.  **Activate the virtual environment:**
    -   On Windows:
        ```bash
        .\venv\Scripts\activate
        ```
    -   On macOS/Linux:
        ```bash
        source venv/bin/activate
        ```

4.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Run the FastAPI backend:**
    Open a terminal and run the following command:
    ```bash
    uvicorn main:app --reload
    ```
    The backend API will be accessible at `http://127.0.0.1:8000`.

6.  **Run the Streamlit frontend:**
    Open another terminal and run the following command:
    ```bash
    streamlit run streamlit_app.py
    ```
    The application will be accessible at `http://localhost:8501`.

## User Data

Users are stored in an in-memory dictionary.
Initial users:
-   **Alice**: PIN `1234`, Balance `1000`
-   **Bob**: PIN `5678`, Balance `500`

