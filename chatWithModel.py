import os
import requests
from dotenv import load_dotenv

# LangChain imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain.tools import tool
from langchain.agents import initialize_agent, Tool, AgentType

# Load API key from .env
load_dotenv()

# 1. LLM: Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# 2. Memory (stores chat history)
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# 3. Weather tool (live API)
@tool
def get_weather(city: str) -> str:
    """Get current weather for a given city."""
    try:
        url = f"https://wttr.in/{city}?format=3"
        return requests.get(url).text
    except Exception as e:
        return f"Error fetching weather: {e}"

tools = [
    Tool(
        name="Weather",
        func=get_weather,
        description="Use this to get the current weather of a city."
    )
]

# 4. Agent with tool usage + memory
agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,  # More forgiving
    verbose=True,
    memory=memory,
    handle_parsing_errors=True  # <--- THIS stops the crash
)


# 5. Chat loop
print("🤖 Gemini Chatbot (type 'exit' to quit)\n")
while True:
    query = input("You: ")
    if query.lower() in ["exit", "quit"]:
        break
    response = agent.invoke({"input": query})
    print("Bot:", response["output"])


