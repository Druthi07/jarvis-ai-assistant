# Jarvis - Personal AI Assistant

A self-hosted AI-powered personal assistant built with FastAPI, LLAMA (via Ollama), and vector embeddings. Jarvis can understand user queries contextually, retrieve relevant knowledge, and generate intelligent responses.

## Features

Self-Hosted LLAMA LLM- Uses Ollama to run LLAMA2 locally  
Vector Database - Stores and retrieves knowledge using semantic embeddings (supports Pinecone or in-memory store)

Knowledge Management - Add, retrieve, and search knowledge dynamically  
Conversation History - Maintains chat history for context-aware conversations  
RAG  - Combines retrieved knowledge with LLM for better responses  
Interactive CLI UI - User-friendly chatbot interface  
RESTful API - FastAPI backend with multiple endpoints  

## Tech Stack

- Backend: FastAPI, Uvicorn
- LLM: Ollama (LLAMA2)
- Embeddings: SentenceTransformers (all-MiniLM-L6-v2)
- Vector Store: Pinecone (optional) / In-Memory Store
- Frontend: Python CLI
- Language: Python 3.8+

## Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai) (for running LLAMA locally)
- NVIDIA GPU recommended (but CPU works too)

## Installation

 1. Clone the Repository
```bash
git clone https://github.com/yourusername/jarvis-ai-assistant.git
cd jarvis-ai-assistant
```

2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

 3. Install Ollama
Download and install Ollama from [https://ollama.ai](https://ollama.ai)

 4. Pull LLAMA Model
In a terminal, run:
```bash
ollama pull llama2
```

You can also use other models:
```bash
ollama pull mistral
ollama pull neural-chat
```

# Setup
 1. Start Ollama Server
In a terminal, run:
```bash
ollama serve
```

The server will start on `http://localhost:11434`

 2. Start FastAPI Server
In another terminal:
```bash
cd path/to/jarvis-ai-assistant
python main.py
```

The API will be available at `http://localhost:8000`

 3. Start the Chatbot UI
In another terminal:
```bash
cd path/to/jarvis-ai-assistant
python chatbot_ui.py
```

 Usage

 Interactive CLI
```
You: What is the weather?
Jarvis: Based on the context provided, today's weather is sunny and 72°F.

You: add
Enter topic: Python Tips
Enter content: Python is a versatile programming language known for its simplicity and readability.

You: retrieve
Enter topic to retrieve: Python
Topic: python tips, Content: Python is a versatile programming language..., Score: 0.85

You: history
Conversation History:
USER: What is the weather?
ASSISTANT: Jarvis: Based on the context provided, today's weather is sunny and 72°F.
...

You: quit
```

#API Endpoints

1. Chat
**POST** `/chat`
```json
{
  "question": "What is the weather?"
}
```
Response:
```json
{
  "answer": "Jarvis: Today's weather is sunny and 72°F",
  "conversation_id": 1
}
```

 2. Add Knowledge
**POST** `/add-knowledge`
```json
{
  "topic": "Machine Learning",
  "content": "Machine learning is a subset of AI that enables systems to learn from data."
}
```
Response:
```json
{
  "status": "success",
  "message": "Added knowledge 'machine learning' to knowledge base"
}
```

 3. Retrieve Knowledge
**GET** `/retrieve?topic=weather`
```json
{
  "topic": "weather",
  "content": "Today's weather is sunny and 72°F",
  "score": 0.92
}
```

4. Get Conversation History
**GET** `/history`
```json
{
  "history": [
    {"role": "user", "content": "What is the weather?"},
    {"role": "assistant", "content": "Jarvis: Today's weather is sunny and 72°F"}
  ]
}
```

5. Clear History
**POST** `/clear-history`
```json
{
  "status": "success",
  "message": "Conversation history cleared"
}
```

 6. Root Endpoint
**GET** `/`
```json
{
  "name": "Jarvis - Personal AI Assistant",
  "endpoints": [...]
}
```

 Project Structure

```
jarvis-ai-assistant/
├── main.py                 # FastAPI backend server
├── chatbot_ui.py          # Interactive CLI interface
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Configuration

### Environment Variables

Set Pinecone API key (optional):
```bash
set PINECONE_API_KEY=your_api_key_here
```

### Change LLM Model

Edit `main.py` line 18:
```python
LLM_MODEL = "llama2"  # Change to: mistral, neural-chat, etc.
```

### Change Port

Edit `main.py` last line:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Change port as needed
```

## Knowledge Base

### Initial Knowledge
Jarvis comes with built-in knowledge about:
- Weather
- Current time
- Current date
- Today's date and time
- Greeting
- General help

### Adding Custom Knowledge
Use the UI (`add` command) or API endpoint to expand the knowledge base dynamically.

## How It Works

1. **User Input**: User asks a question via CLI or API
2. **Embedding**: Question is converted to vector embedding
3. **Retrieval**: Relevant knowledge is retrieved from vector store
4. **Context Building**: Retrieved knowledge becomes context
5. **LLM Processing**: LLAMA generates response using context
6. **Response**: Intelligent answer is returned to user
7. **History**: Conversation is stored for context awareness

## Troubleshooting

### Ollama Connection Failed
```
 Ollama connection failed
Run: ollama serve (in another terminal)
Then: ollama pull llama2
```
**Solution**: Make sure Ollama server is running on `localhost:11434`

### Port 8000 Already in Use
```
ERROR: [Errno 10048] error while attempting to bind on address ('0.0.0.0', 8000)
```
**Solution**: 
```powershell
# Kill existing process on port 8000
$proc = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($proc) { Get-Process -Id $proc.OwningProcess | Stop-Process -Force }
```

### LLAMA Model Not Found
```
Error: model 'llama2' not found
```
**Solution**:
```bash
ollama pull llama2
```

### Memory Issues
If running on limited RAM, use lighter models:
```bash
ollama pull neural-chat  # Smaller model
ollama pull orca-mini    # Even smaller
```

## Performance Tips

- **GPU Acceleration**: Ensure NVIDIA drivers are installed for CUDA support
- **Model Size**: Use `neural-chat` or `orca-mini` for faster responses on limited hardware
- **Temperature**: Lower temperature (< 0.5) for more deterministic responses
- **Context Length**: Adjust `OLLAMA_CONTEXT_LENGTH` for longer conversations

## Future Enhancements

- [ ] Web UI with React/Vue
- [ ] Multi-user support
- [ ] Database persistence (PostgreSQL)
- [ ] Advanced RAG with re-ranking
- [ ] Fine-tuning capabilities
- [ ] Voice input/output
- [ ] Docker containerization
- [ ] Advanced memory management

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

Contributions are welcome! Feel free to:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section



---

