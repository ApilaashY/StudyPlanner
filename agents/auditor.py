import os
from google import genai
from google.genai import types
from pdfparser import parse_pdf
from schemas.DocAudit import DocAudit
import dotenv

USECACHE = False # Setting this to true will just use the previous AI usage's output

class Auditor():
    """
    Agent responsible for analyzing textbook and topic PDFs to extract 
    metadata such as difficulty and prerequisites.
    """
    def __init__(self, textbook: str, topicsfile: str):
        self.textbook = textbook
        self.topicsfile = topicsfile
        self.topics = []

    def audit(self) -> list[DocAudit]:
        """
        Processes PDFs and uses Gemini AI to audit topics.
        """
        api_key = dotenv.dotenv_values(".env").get("GEMINI_API_KEY")
        if not api_key:
            api_key = os.getenv("GEMINI_API_KEY")
        client = genai.Client(api_key=api_key) 

        # Get textbook and topic data
        self.textbook_data = parse_pdf(self.textbook)
        topic_data = parse_pdf(self.topicsfile)

        # Audit topics with Gemini or load from cache
        if USECACHE:
            with open("agents/auditsample.txt", "r") as f:
                data = f.read()
        else:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=f"""
                You are an expert in education. Your task is to analyze the following textbook content and determine the difficulty level and prerequisites for each topic.
                Notes:
                - If a topic has no prerequisites, don't put anything in the prerequisites list
                - If a topic has multiple prerequisites, list them all in the prerequisites list comma separated

                Midterm Topics:
                {topic_data}

                Textbook Content:
                {self.textbook_data}

                Please provide your analysis in the following format and do not include any additional text or the square brackets. Also make sure that for every topic in a prerequisite list, the topic comes before, word for word, the current topic in the list:
                Topic: [Topic Name]
                Difficulty: [0.0-1.0]
                Prerequisites: [List of prerequisites topic names]

                Topic: [Next Topic Name]
                Difficulty: [0.0-1.0]
                Prerequisites: [List of prerequisites topic names]
                ...
                """
            )
            with open("agents/auditsample.txt", "w") as f:
                f.write(response.text)
            data = response.text

        # Parse data into DocAudit objects
        for group in data.split("\n\n"):
            lines = group.split("\n")
            self.topics.append(DocAudit(lines[0], lines[1], lines[2]))
        
        # Do a check to see if each prerequisite is in the list of topics
        for topic in self.topics:
            for prerequisite in topic.prerequisites:
                if prerequisite.strip().lower() not in [t.topic.strip().lower() for t in self.topics]:
                    print(f"Prerequisite {prerequisite.strip()} not found in topics")
                    self.topics.remove(topic)
                    return

        return self.topics