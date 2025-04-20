import secrets
from langchain_openai import ChatOpenAI
from browser_use import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

import asyncio

import os

llm = ChatGoogleGenerativeAI(model='gemini-1.5-flash-latest', api_key=os.getenv("GEMINI_API_KEY"))

async def main():
    agent = Agent(
        task="find the configureation of samsung s21 ",
        llm=llm,
    )
    result = await agent.run()
    print(result)

    # Write to file with UTF-8 encoding
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(str(result))
        
asyncio.run(main())