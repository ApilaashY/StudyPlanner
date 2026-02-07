# Exam Study Planner - Multi-Agent System

A comprehensive study planning tool that leverages a multi-agent orchestration to analyze textbook content, exam topics, and generate a personalized 21-day study schedule with daily practice questions.

## 🚀 Features

- **Intelligent PDF Analysis**: Automatically parses textbook and midterm topic PDFs.
- **Automated Scheduling**: Generates a 21-day study plan considering topic difficulty and prerequisites.
- **Practice Question Generation**: Creates 10 unique practice questions per day based on the study schedule.
- **Calendar Integration**: Exports study sessions to CSV and ICS (iCalendar) formats.
- **Multi-Course Support**: Add multiple courses and process them individually.

## 🤖 Multi-Agent System

The project utilizes three distinct agents collaborating to produce the final study materials:

### 1. Auditor Agent (`agents/auditor.py`)

- **Responsibility**: Content Analysis & Dependency Mapping.
- **Function**: Parses the textbook and exam topics. It uses Gemini AI to determine the difficulty level (0.0-1.0) of each topic and identifies necessary prerequisites.
- **Output**: A list of audited topics.

### 2. Scheduler Agent (`agents/scheduler.py`)

- **Responsibility**: Time Management & Sequencing.
- **Function**: Takes the audited topics and textbook data to construct a logical 21-day study progression. It ensures that prerequisite topics are studied before advanced ones and allocates more time to difficult areas.
- **Output**: A daily study plan, exportable to `_schedule.csv` and `_schedule.ics`.

### 3. Questioner Agent (`agents/questioner.py`)

- **Responsibility**: Reinforcement & Assessment.
- **Function**: Based on the daily schedule and textbook content, it generates 10 practice questions and answers per day. The questions increase in difficulty to test comprehension and application.
- **Output**: A structured assessment file `_questions.csv`.

## 🛠️ Installation

1.  **Clone the repository**:

    ```bash
    git clone <repository-url>
    cd bxtheoryproject
    ```

2.  **Set up environment variables**:
    Copy the `.env-template` file to `.env` and add your Gemini API key:

    ```bash
    cp .env-template .env
    ```

    Then, open `.env` and add your key:

    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## 📖 Usage

Run the main script to start the interactive session:

```bash
python main.py
```

### Workflow:

1.  **Add Course**: Enter the name of the course and provide paths to your textbook PDF and midterm topics PDF.
2.  **Main Menu**: Choose between processing a course, adding another course, or exiting.
3.  **Select Course**: Pick a course from your list to work on.
4.  **Process**: Generate a schedule, practice questions, or both for the **selected course**.
5.  **Output**: Check the generated files (e.g., `physics_schedule.csv`, `physics_questions.csv`) in the root directory.

## 📁 Project Structure

- `main.py`: Entry point for the application.
- `agents/`: Contains the logic for Auditor, Scheduler, and Questioner.
- `schemas/`: Data models (e.g., `DocAudit`).
- `data/`: Directory for input documents.
- `pdfparser.py`: Utility for extracting text from PDF files using `PyMuPDF`.
- `requirements.txt`: Python package requirements.

---

_Developed for the b(x) Theory AI Engineer assessment._
