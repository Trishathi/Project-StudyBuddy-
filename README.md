## Project Overview

The AI Study Buddy is a powerful, all-in-one learning application built with Streamlit and the Gemini API. It's designed to be your personalized study assistant, offering a range of dynamic features to help you learn and retain information more effectively.

This project was developed as a comprehensive case study in creating a user-centric AI application, focusing on robust functionality, a clean user interface, and intelligent content generation.

## Features

* **Quick Notes Generator:** Instantly create concise, bullet-point summaries on any topic.
* **Explain & Summarize:** Paste in complex material and get simplified explanations or condensed summaries.
* **Adaptive Quiz:** Generate a 5-question multiple-choice quiz from your notes, complete with explanations for each answer.
* **Interactive Flashcards:** Convert any text into a set of interactive, flip-style flashcards for spaced repetition review.
* **Personalized Learning Log:** Save your quick notes and chat conversations in a central log to revisit them anytime.
* **AI Chat Buddy:** A conversational assistant that can answer your questions, explain concepts, and provide additional context.
* **Customizable UI:** Adjust the font size to your preference and enjoy a modern, dark-themed interface designed for comfortable study sessions.

## Technologies Used

* **Streamlit:** For building the interactive web application and user interface.
* **Google Gemini API:** The core large language model (LLM) that powers all AI-driven features.
* **Python:** The main programming language for the entire application.
* **Requests:** For handling API calls to the Gemini service.

## Installation & Setup

### Prerequisites

You need a **Google Gemini API Key** to run this application. You can obtain one from the [Google AI Studio](https://ai.google.dev/docs/gemini_api_key).

### Steps

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/YourUsername/ai-study-buddy.git](https://github.com/YourUsername/ai-study-buddy.git)
    cd ai-study-buddy
    ```

2.  **Create a Virtual Environment (Recommended):**
    ```bash
    python -m venv venv
    # On Windows
    .\venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    pip install streamlit
    ```
    (Note: You will need to create a `requirements.txt` file with `streamlit`, `requests`, and any other libraries you used).

4.  **Set Your API Key:**
    Set your Gemini API key as an environment variable.
    * **On Windows:**
        ```bash
        set GEMINI_API_KEY=AIzaSyBX_zTRvsqkZOp6xx069_Pz0ngmQ97_frQ
        ```
    * **On macOS/Linux:**
        ```bash
        export GEMINI_API_KEY=AIzaSyBX_zTRvsqkZOp6xx069_Pz0ngmQ97_frQ
        ```

5.  **Run the Application:**
    ```bash
    python -m streamlit run studybuddy5.py
    ```

The application will launch in your default web browser.

## Project Structure

The project is a single, self-contained Python script (`sb_single_final.py`) for easy deployment and use. The code is logically organized into sections for API handling, session state management, UI components, and the main application logic.

## Future Enhancements

* **Data Persistence:** Implement a database (like SQLite or a simple JSON file) to save the learning log across sessions.
* **User Authentication:** Add user login functionality to allow multiple users to have their own personalized learning logs.
* **Advanced Quiz Types:** Introduce other quiz formats like fill-in-the-blanks or short-answer questions.
* **Adaptive Learning:** Use a user's quiz performance to automatically generate more challenging content on topics they struggle with.

## Acknowledgements

I’m grateful to my lecturers for their support through online classes and to the Streamlit community for the resources that helped me complete this project.
