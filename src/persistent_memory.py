
import json
import os


class PersistentMemory:

    def __init__(self, file_path="memory/conversation_history.json"):

        self.file_path = file_path

        # Create memory folder if it doesn't exist
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        # Load previous conversations
        self.history = self.load_memory()

    def load_memory(self):

        if not os.path.exists(self.file_path):
            return []

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError):
            print("Could not load memory. Starting with empty memory.")
            return []

    def save_memory(self):

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(self.history, file, indent=4, ensure_ascii=False)

    def add_message(self, role, content):

        message = {
            "role": role,
            "content": content
        }

        self.history.append(message)

        self.save_memory()

    def get_history(self):

        return self.history

    def clear_memory(self):

        self.history = []

        self.save_memory()
