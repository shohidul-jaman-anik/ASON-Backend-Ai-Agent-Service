from quart import Quart, request, jsonify, websocket
from langchain_google_genai import ChatGoogleGenerativeAI
from browser_use import Agent
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()

app = Quart(__name__)

# Initialize the LLM
llm = ChatGoogleGenerativeAI(
    model='gemini-1.5-flash-latest',
    api_key=os.getenv("GEMINI_API_KEY")
)

async def run_agent(task):
    """Helper function to run the agent asynchronously."""
    agent = Agent(task=task, llm=llm)
    return await agent.run()

@app.route('/run-agent', methods=['POST'])
async def execute_agent():
    try:
        data = await request.get_json()
        task = data.get('task')
        if not task:
            return jsonify({'error': 'Missing "task" parameter'}), 400

        result = await run_agent(task)
        return jsonify({
            'status': 'success',
            'result': str(result)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.websocket('/ws')
async def websocket_handler():
    while True:
        try:
            data = await websocket.receive_json()
            task = data.get('task')
            
            if not task:
                await websocket.send_json({
                    'status': 'error',
                    'message': 'Missing "task" parameter'
                })
                continue
                
            result = await run_agent(task)
            await websocket.send_json({
                'status': 'success',
                'result': str(result)
            })
            
        except websocket.exceptions.ConnectionClosed:
            break
        except Exception as e:
            await websocket.send_json({
                'status': 'error',
                'message': f'Server error: {str(e)}'
            })

@app.route('/')
async def client():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Agent WebSocket Client</title>
    </head>
    <body>
        <h2>Agent Task Executor</h2>
        <input type="text" id="taskInput" placeholder="Enter your task" style="width: 300px;">
        <button onclick="sendMessage()">Execute Task</button>
        <div id="output" style="margin-top: 20px;"></div>

        <script>
            const ws = new WebSocket('ws://' + window.location.host + '/ws');
            const outputDiv = document.getElementById('output');
            
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                const messageElement = document.createElement('div');
                
                if(data.status === 'success') {
                    messageElement.innerHTML = `
                        <strong>Result:</strong><br>
                        <pre>${data.result}</pre>
                        <hr>
                    `;
                } else {
                    messageElement.innerHTML = `
                        <strong style="color: red;">Error:</strong> 
                        ${data.message}
                        <hr>
                    `;
                }
                
                outputDiv.prepend(messageElement);
            };

            function sendMessage() {
                const task = document.getElementById('taskInput').value.trim();
                if(!task) return alert('Please enter a task');
                
                ws.send(JSON.stringify({ task: task }));
                document.getElementById('taskInput').value = '';
            }
        </script>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)