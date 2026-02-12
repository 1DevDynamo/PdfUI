Creating a PDF reader using Streamlit and Google Gemini

A) Setting up the environment

1. Use a new terminal
2. Navigate to the project directory using cd command 
   cd PathUI
3. creare a virtual environment using the following command
    python -m venv venv (u can give any name to the virtual environment here 2nd venv is name)
4. Activate the virtual environment using the following command
    venv\Scripts\Activate.ps1
5. Install the required packages using the following command
    pip install -r requirements.txt    OR
    python -m pip install streamlit google-generativeai python-dotenv pypdf
6. Check using python -m pip list


B) API Key

1. Get the API key from Google Gemini
2. Create a .env file in the root directory of the project
3. Add the API key to the .env file
   Gemini_Key = whatevereitis12321
4. Check using python -m dotenv -v

C) Configure the loader

1. Create a new file named config.py in the root directory of the project
2. Add the code to the config.py file for accesing the API key from the .env file

