from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os
from typing import List
from datetime import datetime
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
import requests
import numpy as np

app = FastAPI()

# Initialize Ollama for LLM
OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "llama2"  # or mistral, neural-chat, etc.
ollama_available = False

try:
    response = requests.get(f"{OLLAMA_URL}/api/tags")
    if response.status_code == 200:
        ollama_available = True
        print("✓ Ollama connected successfully")
    else:
        print("  Ollama not responding. Install Ollama from https://ollama.ai")
except Exception as e:
    print(f" Ollama connection failed: {e}")
    print("    Run: ollama serve (in another terminal)")
    print("    Then: ollama pull llama2")

# Initialize Pinecone
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", None)
INDEX_NAME = "jarvis-knowledge"
index = None

if PINECONE_API_KEY:
    try:
        pc = Pinecone(api_key=PINECONE_API_KEY)
        index = pc.Index(INDEX_NAME)
        print("✓ Pinecone connected successfully")
    except Exception as e:
        print(f"  Pinecone connection failed: {e}")
        print("Running in demo mode with keyword search")
else:
    print(" No PINECONE_API_KEY found. Running in demo mode with keyword search")

# Load embedding model
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# Initial knowledge base
INITIAL_KNOWLEDGE = {
    "weather": "Today's weather is sunny and 72°F",
    "time": f"The current time is {datetime.now().strftime('%I:%M %p')}",
    "date": f"Today's date is {datetime.now().strftime('%B %d, %Y')}",
    "today": f"Today is {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}",
    "greeting": "Hello! I'm Jarvis, your personal AI assistant",
    "help": "I can help with weather, time, date, and general questions"
}

# Initialize Pinecone with initial knowledge
def initialize_pinecone():
    """Store initial knowledge in Pinecone"""
    if not index:
        return
    try:
        for topic, content in INITIAL_KNOWLEDGE.items():
            embedding = embedder.encode(content).tolist()
            index.upsert(vectors=[(topic, embedding, {"topic": topic, "content": content})])
        print("✓ Pinecone initialized with knowledge base")
    except Exception as e:
        print(f"Error initializing Pinecone: {e}")

# Initialize on startup
initialize_pinecone()

class Query(BaseModel):
    question: str

class Knowledge(BaseModel):
    topic: str
    content: str

# Conversation history
conversation_history = []

# In-memory vector store for demo mode
knowledge_store = {}
for topic, content in INITIAL_KNOWLEDGE.items():
    embedding = embedder.encode(content).tolist()
    knowledge_store[topic] = {"content": content, "embedding": embedding}

@app.post("/chat")
def chat(query: Query):
    """Main chat endpoint - retrieves knowledge and generates response using LLM"""
    question = query.question.lower()
    
    # Store user question
    conversation_history.append({"role": "user", "content": query.question})
    
    # Retrieve relevant knowledge
    context = retrieve_context(question)
    
    # Generate answer using LLM
    answer = generate_response(query.question, context)
    
    # Store response
    conversation_history.append({"role": "assistant", "content": answer})
    
    return {
        "answer": answer,
        "conversation_id": len(conversation_history)
    }

@app.post("/add-knowledge")
def add_knowledge(knowledge: Knowledge):
    """Add new knowledge to vector database (Pinecone or in-memory)"""
    try:
        topic = knowledge.topic.lower()
        content = knowledge.content
        
        # Create embedding
        embedding = embedder.encode(content).tolist()
        
        if index:
            # Store in Pinecone
            index.upsert(vectors=[(topic, embedding, {"topic": topic, "content": content})])
            return {
                "status": "success",
                "message": f"Added knowledge '{topic}' to Pinecone"
            }
        else:
            # Store in-memory
            knowledge_store[topic] = {"content": content, "embedding": embedding}
            return {
                "status": "success",
                "message": f"Added knowledge '{topic}' to knowledge base"
            }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/retrieve")
def retrieve(topic: str):
    """Retrieve knowledge from vector database (Pinecone or in-memory)"""
    try:
        # Create embedding for search
        query_embedding = embedder.encode(topic).tolist()
        
        if index:
            # Search in Pinecone
            results = index.query(vector=query_embedding, top_k=1, include_metadata=True)
            
            if results['matches']:
                match = results['matches'][0]
                metadata = match['metadata']
                return {
                    "topic": metadata.get("topic"),
                    "content": metadata.get("content"),
                    "score": match['score']
                }
            return {"error": "Topic not found"}
        else:
            # Search in-memory store
            best_match = None
            best_score = 0
            
            for stored_topic, data in knowledge_store.items():
                stored_embedding = data["embedding"]
                # Cosine similarity
                query_vec = np.array(query_embedding)
                stored_vec = np.array(stored_embedding)
                similarity = np.dot(query_vec, stored_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(stored_vec))
                
                if similarity > best_score:
                    best_score = similarity
                    best_match = stored_topic
            
            if best_match and best_score > 0.3:
                return {
                    "topic": best_match,
                    "content": knowledge_store[best_match]["content"],
                    "score": float(best_score)
                }
            return {"error": "Topic not found"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/history")
def get_history():
    """Get conversation history"""
    return {"history": conversation_history}

@app.post("/clear-history")
def clear_history():
    """Clear conversation history"""
    global conversation_history
    conversation_history = []
    return {"status": "success", "message": "Conversation history cleared"}

def search_knowledge_base(question: str) -> str:
    """Search knowledge base using vector similarity (Pinecone or in-memory)"""
    try:
        # Create embedding for the question
        question_embedding = embedder.encode(question).tolist()
        
        if index:
            # Search Pinecone
            results = index.query(vector=question_embedding, top_k=1, include_metadata=True)
            
            if results['matches'] and results['matches'][0]['score'] > 0.5:
                match = results['matches'][0]
                return f"Jarvis: {match['metadata'].get('content', 'No content found')}"
        else:
            # Search in-memory store with vector similarity
            best_match = None
            best_score = 0
            
            for stored_topic, data in knowledge_store.items():
                stored_embedding = data["embedding"]
                # Cosine similarity
                query_vec = np.array(question_embedding)
                stored_vec = np.array(stored_embedding)
                similarity = np.dot(query_vec, stored_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(stored_vec))
                
                if similarity > best_score:
                    best_score = similarity
                    best_match = stored_topic
            
            if best_match and best_score > 0.3:
                return f"Jarvis: {knowledge_store[best_match]['content']}"
        
        return f"Jarvis: I'm not sure about that. Could you ask about something else?"
    except Exception as e:
        return f"Jarvis: Error searching database: {str(e)}"

def retrieve_context(question: str) -> str:
    """Retrieve relevant knowledge as context for LLM"""
    try:
        question_embedding = embedder.encode(question).tolist()
        contexts = []
        
        if index:
            # Search Pinecone for multiple relevant results
            results = index.query(vector=question_embedding, top_k=3, include_metadata=True)
            for match in results.get('matches', []):
                if match['score'] > 0.3:
                    contexts.append(match['metadata'].get('content', ''))
        else:
            # Search in-memory store for relevant results
            scored_topics = []
            for stored_topic, data in knowledge_store.items():
                stored_embedding = data["embedding"]
                query_vec = np.array(question_embedding)
                stored_vec = np.array(stored_embedding)
                similarity = np.dot(query_vec, stored_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(stored_vec))
                if similarity > 0.2:
                    scored_topics.append((similarity, data["content"]))
            
            # Get top 3 results
            scored_topics.sort(reverse=True)
            contexts = [content for _, content in scored_topics[:3]]
        
        return "\n".join(contexts) if contexts else "No relevant context found."
    except Exception as e:
        return f"Error retrieving context: {str(e)}"

def generate_response(question: str, context: str) -> str:
    """Generate response using Ollama LLM with retrieved context"""
    if not ollama_available:
        # Fallback to simple retrieval
        return search_knowledge_base(question)
    
    try:
        # Build prompt with context
        prompt = f"""You are Jarvis, a helpful personal AI assistant. Answer the user's question based on the provided context. 
        
Context:
{context}

User Question: {question}

Answer concisely and helpfully:"""
        
        # Call Ollama API
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": LLM_MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return f"Jarvis: {result.get('response', 'No response generated').strip()}"
        else:
            return f"Jarvis: Error generating response (status {response.status_code})"
    
    except requests.exceptions.Timeout:
        return "Jarvis: Response took too long. Try again."
    except Exception as e:
        return f"Jarvis: Error: {str(e)}"

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "Jarvis - Personal AI Assistant",
        "endpoints": [
            "POST /chat - Send a message",
            "POST /add-knowledge - Add knowledge",
            "GET /retrieve - Retrieve knowledge",
            "GET /history - Get conversation history",
            "POST /clear-history - Clear history"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    print(" Starting Jarvis AI Assistant on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)

