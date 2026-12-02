# DealScout Setup Guide

## Prerequisites
1. **Python**: You need Python installed on your computer.
   - Download from [python.org](https://www.python.org/downloads/)
   - **Important**: During installation, check "Add Python to PATH"

## Step-by-Step Installation

1. **Unzip the Project**
   - Extract the `DealScout.zip` file to a folder on your computer (e.g., Desktop).

2. **Open Terminal / Command Prompt**
   - Windows: Press `Win + R`, type `cmd`, press Enter.
   - Mac/Linux: Open `Terminal`.

3. **Navigate to the Project Folder**
   - Type `cd` followed by the path to the extracted folder.
   - Example: 
     ```bash
     cd Desktop/DealScout
     ```

4. **Install Dependencies**
   - Run the following command to install required libraries:
     ```bash
     pip install django duckduckgo-search requests pillow
     ```

5. **Run the Server**
   - Start the application with:
     ```bash
     python manage.py runserver
     ```
   - You should see output saying "Starting development server at http://127.0.0.1:8000/"

6. **Open in Browser**
   - Open Chrome or any browser and visit: [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Troubleshooting
- **"python is not recognized"**: Try using `python3` instead of `python`.
- **"ModuleNotFoundError"**: Make sure you ran the `pip install` command successfully.
- **Port already in use**: If port 8000 is busy, run `python manage.py runserver 8080` and visit port 8080 instead.
