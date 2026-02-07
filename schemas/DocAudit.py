class DocAudit():
    def __init__(self, topic: str, difficulty: str, prerequisites: list[str]):
        self.topic = topic.split(":")[-1].strip()
        self.difficulty = float(difficulty.split(":")[-1].strip())
        if (prerequisites.split(":")[-1].strip() == ""):
            self.prerequisites = []
        else:
            self.prerequisites = prerequisites.split(":")[-1].strip().split(",")
    
    def __str__(self):
        return f"Topic: {self.topic}"

    def __repr__(self):
        return self.__str__()