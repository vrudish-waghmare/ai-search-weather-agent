# Import Libraries
import os 
from dotenv import load_dotenv
from langchain_groq import ChatGroq 
from langchain_tavily import TavilySearch
from langchain.tools import tool 
from langchain.agents import create_agent
import requests
load_dotenv()

# Load environments 
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")


# Create Tavily tool 
search_tool = TavilySearch(max_results=2)

# Create Weather tool 
@tool 
def get_weather_data(city: str)->str: 
    """Fetch current weather information for a city"""
    url = (
        f"https://api.weatherstack.com/current?"
        f"access_key={WEATHERSTACK_API_KEY}&query={city}"
    )
    response = requests.get(url)
    data = response.json()
    return (
        f"City: {city}\n" 
        f"Temperature: {data['current']['temperature']}°C\n"
        f"Weather: {data['current']['weather_descriptions'][0]}\n" 
        f"Humidity: {data['current']['humidity']}%"
    )

# Create model 
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=GROQ_API_KEY
)

# Create agent 
agent = create_agent(
    model=llm,
    tools=[search_tool, get_weather_data],
    system_prompt="You are a helpful assistant."
)

# Invovation
response = agent.invoke({"messages": [{"role": "user", "content": "How is the weather in nagpur"}]})

print(response['messages'][-1].content)















