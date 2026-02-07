import agents.auditor
import agents.scheduler
import agents.questioner
import dotenv
from schemas.DocAudit import DocAudit
import os

def get_valid_path(prompt):
    while True:
        path = input(prompt).strip()
        if os.path.exists(path):
            return path
        print(f"Error: Path '{path}' does not exist. Please try again.")
    
if __name__ == "__main__":
    dotenv.load_dotenv()
    print("========================================")
    print("   Exam Study Planner - Multi-Agent      ")
    print("========================================")
    
    courses = {}
    
    def add_course():
        name = input("Enter course name (e.g., Physics): ").strip()
        textbook_path = get_valid_path(f"Enter path to '{name}' textbook PDF: ")
        topics_path = get_valid_path(f"Enter path to '{name}' midterm topics PDF: ")
        
        print(f"\nAnalyzing '{name}' textbook and topics...")
        auditor = agents.auditor.Auditor(textbook_path, topics_path)
        topics = auditor.audit()
        
        if topics:
            courses[name] = {
                "topics": topics,
                "textbook_data": auditor.textbook_data,
                "schedule": None,
                "questions": None
            }
            print(f"Successfully added {name} with {len(topics)} topics.")
        else:
            print(f"Failed to analyze {name} topics.")

    # Initial course addition
    add_course()

    while True:
        print("\n================ MAIN MENU ================")
        print(f"Courses Loaded: {', '.join(courses.keys()) if courses else 'None'}")
        print("1. Select a Course to Process")
        print("2. Add Another Course")
        print("3. Exit")
        choice = input("Select an option (1-3): ")

        if choice == '1':
            if not courses:
                print("No courses added yet.")
                continue
            
            print("\nSelect a course:")
            course_list = list(courses.keys())
            for i, name in enumerate(course_list):
                print(f"{i+1}. {name}")
            
            try:
                c_choice = int(input(f"Select (1-{len(course_list)}): ")) - 1
                selected_name = course_list[c_choice]
                selected_course = courses[selected_name]
            except (ValueError, IndexError):
                print("Invalid selection.")
                continue

            print(f"\n--- Processing: {selected_name} ---")
            print("1. Generate Schedule (CSV & ICS)")
            print("2. Generate Study Questions (CSV)")
            print("3. Generate Both")
            print("4. Back to Main Menu")
            sub_choice = input("Select an option (1-4): ")

            safe_name = selected_name.lower().replace(" ", "_")

            if sub_choice in ['1', '3']:
                print(f"\nGenerating 21-day study schedule for {selected_name}...")
                scheduler = agents.scheduler.Scheduler(selected_course["topics"])
                selected_course["schedule"] = scheduler.schedule(selected_course["textbook_data"])
                scheduler.toCSV(f"{safe_name}_schedule.csv")
                scheduler.toICS(f"{safe_name}_schedule.ics")
                print(f"Done! Saved to '{safe_name}_schedule.csv' and '{safe_name}_schedule.ics'.")

            if sub_choice in ['2', '3']:
                # Ensure schedule is available
                if not selected_course["schedule"]:
                    print(f"Generating schedule dependency for {selected_name}...")
                    scheduler = agents.scheduler.Scheduler(selected_course["topics"])
                    selected_course["schedule"] = scheduler.schedule(selected_course["textbook_data"])
                
                print(f"Generating practice questions for {selected_name}...")
                questioner = agents.questioner.Questioner(selected_course["schedule"])
                selected_course["questions"] = questioner.generateQuestions(selected_course["textbook_data"])
                questioner.toCSV(f"{safe_name}_questions.csv")
                print(f"Done! Saved to '{safe_name}_questions.csv'.")

        elif choice == '2':
            add_course()

        elif choice == '3':
            print("Goodbye!")
            break
