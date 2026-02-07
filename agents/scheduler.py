import os
from google import genai
from google.genai import types
from schemas.DocAudit import DocAudit
import dotenv
from datetime import datetime, timedelta

USECACHE = False # Setting this to true will just use the previous AI usage's output

class Scheduler():
    """
    Agent responsible for creating a logical study progression over 21 days
    based on audited topics and textbooks.
    """
    def __init__(self, topics: list[DocAudit]):
        self.topics = topics

    
    def schedule(self, textbook_data) -> list[DocAudit]:
        """
        Generates a 21-day study schedule using Gemini AI.
        """
        api_key = dotenv.dotenv_values(".env").get("GEMINI_API_KEY")
        if not api_key:
            api_key = os.getenv("GEMINI_API_KEY")
        client = genai.Client(api_key=api_key) 
        
        # Schedule with Gemini or load from cache
        if USECACHE:
            with open("agents/schedulesample.txt", "r") as f:
                data = f.read()
        else:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=f"""
                You are an expert in education. Your task is to analyze the following textbook content and topics and create a 21 day study schedule.
                Notes:
                - The topics have a difficulty level, when possible, allow more days for topics with higher difficulty. This means that if needed, one topic can be on multiple days
                - Keep in mind, the topics have a prerequisites list. Make sure to study the prerequisites before the topic.
                - For the list of topics for each day, make sure that each topic corresponds word for word with the topic name in the list of topics.

                Topics:
                {self.topics}

                Textbook Content:
                {textbook_data}

                Please provide your analysis in the following format and do not include any additional text or the square brackets. Also make sure for every [List of topics to study], the topics are comma separated:
                [Day Number]
                [List of topics to study]

                [Next Day Number (Up to 21)]
                [List of topics to study]
                ...
                """
            )
            with open("agents/schedulesample.txt", "w") as f:
                f.write(response.text)
            data = response.text

        # Parse data into schedule
        self.schedule = [[] for i in range(21)]
        for group in data.split("\n\n"):
            lines = group.split("\n")

            # Parse schedule
            for topic in lines[1].split(","):
                if int(lines[0].strip()) > 21:
                    continue

                # Find topic and check if it exists
                corTopic = self.findTopic(topic)
                if corTopic is None:
                    print("WARNING: Topic not found: " + topic)
                self.schedule[int(lines[0].strip())-1].append(corTopic)



        return self.schedule
    
    def toCSV(self, filename: str = "schedule.csv"):
        with open(filename, "w") as f:
            f.write("Day,Topics\n")
            for i in range(len(self.schedule)):
                f.write(f"{i+1},{','.join([topic.topic for topic in self.schedule[i]])}\n")

            
            
            
    
    def toICS(self, filename: str = "schedule.ics", daysTill: int = 1):
        start_date = datetime.now() + timedelta(days=daysTill)
        
        with open(filename, "w") as f:
            f.write("BEGIN:VCALENDAR\n")
            f.write("VERSION:2.0\n")
            f.write("PRODID:-//StudyScheduler//Study Schedule//EN\n")
            
            for i in range(len(self.schedule)):
                day_date = start_date + timedelta(days=i)
                # Format: YYYYMMDD
                date_str = day_date.strftime("%Y%m%d")
                
                day_topics = [topic.topic for topic in self.schedule[i]]
                if not day_topics:
                    continue
                    
                topics_str = ", ".join(day_topics)
                
                f.write("BEGIN:VEVENT\n")
                f.write(f"DTSTART;VALUE=DATE:{date_str}\n")
                f.write(f"DTEND;VALUE=DATE:{date_str}\n")
                f.write(f"SUMMARY:Study Session - {topics_str}\n")
                f.write(f"DESCRIPTION:Topics to study today: {topics_str}\n")
                f.write(f"UID:study-session-day-{i+1}@{date_str}\n")
                f.write("END:VEVENT\n")
                
            f.write("END:VCALENDAR\n")
    
    def findTopic(self, topic_name: str) -> DocAudit:
        topic_name = topic_name.strip().lower()

        for topic in self.topics:
            if topic.topic.strip().lower() == topic_name:
                return topic
        return None