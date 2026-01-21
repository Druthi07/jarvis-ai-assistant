import requests
import json

BASE_URL = "http://localhost:8000"

def print_banner():
    print("\n" + "="*50)
    print(" JARVIS - Your AI Assistant")
    print("="*50)
    print("Commands: 'chat', 'add', 'retrieve', 'history', 'clear', 'quit'")
    print("="*50 + "\n")

def chat(question):
    """Send a chat message"""
    try:
        response = requests.post(f"{BASE_URL}/chat", json={"question": question})
        data = response.json()
        print(f"\n{data['answer']}\n")
    except Exception as e:
        print(f"Error: {e}")

def add_knowledge():
    """Add knowledge to database"""
    topic = input("Enter topic: ")
    content = input("Enter content: ")
    try:
        response = requests.post(f"{BASE_URL}/add-knowledge", 
                                json={"topic": topic, "content": content})
        print(f"\n✓ {response.json()['message']}\n")
    except Exception as e:
        print(f"Error: {e}")

def retrieve_knowledge():
    """Retrieve knowledge from database"""
    topic = input("Enter topic to retrieve: ")
    try:
        response = requests.get(f"{BASE_URL}/retrieve", params={"topic": topic})
        data = response.json()
        if "content" in data:
            print(f"\n {data['topic']}: {data['content']}\n")
        else:
            print(f"\n {data['error']}")
            print(f"Available: {', '.join(data['available_topics'])}\n")
    except Exception as e:
        print(f"Error: {e}")

def show_history():
    """Show conversation history"""
    try:
        response = requests.get(f"{BASE_URL}/history")
        history = response.json()['history']
        print("\n Conversation History:")
        print("-" * 50)
        for msg in history:
            print(f"{msg['role'].upper()}: {msg['content']}")
        print("-" * 50 + "\n")
    except Exception as e:
        print(f"Error: {e}")

def main():
    print_banner()
    
    while True:
        user_input = input("You: ").strip().lower()
        
        if not user_input:
            continue
        
        if user_input == "quit":
            print("\n Goodbye!\n")
            break
        elif user_input == "add":
            add_knowledge()
        elif user_input == "retrieve":
            retrieve_knowledge()
        elif user_input == "history":
            show_history()
        elif user_input == "clear":
            try:
                requests.post(f"{BASE_URL}/clear-history")
                print("\n✓ History cleared\n")
            except Exception as e:
                print(f"Error: {e}")
        elif user_input in ["help", "commands"]:
            print("\n Available Commands:")
            print("  - Type any question (e.g., 'What is the weather?')")
            print("  - 'add' - Add knowledge to database")
            print("  - 'retrieve' - Retrieve knowledge")
            print("  - 'history' - View conversation history")
            print("  - 'clear' - Clear history")
            print("  - 'quit' - Exit\n")
        else:
            # Direct chat - accept any input as a question
            chat(user_input)

if __name__ == "__main__":
    main()
