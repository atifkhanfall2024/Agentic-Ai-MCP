from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from langgraph.prebuilt import create_react_agent
load_dotenv()

os.environ['GOOGLE_API_KEY'] = os.getenv('GOOGLE_API_KEY')


async def main():

    client=MultiServerMCPClient(

        {
             "Expense_Tracker":{
                 "command":"python",
                 "args":["main.py"],
                 "transport":"stdio"
             }
        }
    )

    agent = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview")

    tools = await client.get_tools()

    llm = create_react_agent(
      agent , tools
  )
    
    response = await llm.ainvoke(
    {"messages": [("user", "show update list")]}
)

    print(response['messages'][-1].text)

asyncio.run(main())