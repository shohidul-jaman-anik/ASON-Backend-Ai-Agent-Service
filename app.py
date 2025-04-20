from quart import Quart, request, jsonify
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
        # Get the task from the request body
        data = await request.get_json()
        task = data.get('task')
        if not task:
            return jsonify({'error': 'Missing "task" parameter'}), 400

        # Execute the agent
        result = await run_agent(task)
        
        # Return the result
        return jsonify({
            'status': 'success',
            'result': str(result)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)