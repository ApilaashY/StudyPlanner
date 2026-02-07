import os
from google import genai
from google.genai import types
from schemas.DocAudit import DocAudit
import dotenv

USECACHE = False # Setting this to true will just use the previous AI usage's output

class Questioner():
    """
    Agent responsible for generating reinforcement questions and answers
    based on the study schedule.
    """
    def __init__(self, schedule: list[DocAudit]):
        self.schedule = schedule
    
    def generateQuestions(self, textbook_data):
        """
        Generates 10 practice questions per study day using Gemini AI.
        """
        api_key = dotenv.dotenv_values(".env").get("GEMINI_API_KEY")
        if not api_key:
            api_key = os.getenv("GEMINI_API_KEY")
        client = genai.Client(api_key=api_key) 

        # Generate questions with Gemini or load from cache
        if USECACHE:
            with open("agents/questionsample.txt", "r") as f:
                data = f.read()
        else:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=f"""
                You are an expert in education. Your task is to analyze the following textbook content and study schedule and generate questions that the student following the schedule should be able to answer by the end of each day.
                For each day, generate 10 questions and answers increasing in difficulty. The questions should be short answered or computation based if the topic permits.
                Notes:
                - The questions should be based on the topics in the schedule
                - The questions should be based on the textbook content
                - The questions for some day should match the content learned on that day of the schedule
                - Make sure that new line characters are used to separate questions and answers only and not within the questions or answers

                Schedule:
                {self.schedule}

                Textbook Content:
                {textbook_data}

                Please provide your analysis in the following format and do not include any additional text or the square brackets:
                [Day Number]
                [Question 1]
                [Answer 1]
                [Question 2]
                [Answer 2]
                ...
                [Question 10]
                [Answer 10]

                [Next Day Number (Up to 21)]
                [Question 1]
                [Answer 1]
                [Question 2]
                [Answer 2]
                ...
                [Question 10]
                [Answer 10]

                ...
                """
            )
            with open("agents/questionsample.txt", "w") as f:
                f.write(response.text)
            data = response.text


        # Parse data into questions
        self.questions = []
        for group in data.split("\n\n"):
            lines = group.split("\n")
            lines.remove(lines[0])
            self.questions.append([])
            for i in range(10):
                self.questions[-1].append([lines[i*2].strip(), lines[i*2+1].strip()])
        
        return self.questions
    
    def toCSV(self, filename: str = "questions.csv"):
        with open(filename, "w") as f:
            # Write header
            headers = [f"Day {i+1}" for i in range(len(self.questions))]
            f.write(", ")
            f.write(", ".join(headers) + "\n")
            
            # Write questions
            for j in range(10):
                f.write(f"Question {j+1}, ")
                row = []
                for i in range(len(self.questions)):
                    try:
                        row.append(self.questions[i][j][0].replace(",", ";")) # Avoid CSV break
                    except IndexError:
                        row.append("N/A")
                f.write(", ".join(row) + "\n")

            f.write("\n")
            # Write answers
            for j in range(10):
                f.write(f"Answer {j+1}, ")
                row = []
                for i in range(len(self.questions)):
                    try:
                        row.append(self.questions[i][j][1].replace(",", ";")) # Avoid CSV break
                    except IndexError:
                        row.append("N/A")
                f.write(", ".join(row) + "\n")