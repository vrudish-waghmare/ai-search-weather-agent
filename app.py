import os
import streamlit as st
import requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain.tools import tool
from langchain.agents import create_agent

# Load environment variables from .env
load_dotenv()

st.set_page_config(
    page_title="InfoPilot AI",
    page_icon="🧭",
    layout="centered",
    initial_sidebar_state="expanded",
)

# Read keys from environment first, then Streamlit secrets (useful for deployment).
def get_config_value(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name, "")
    except Exception:
        return ""


GROQ_API_KEY = get_config_value("GROQ_API_KEY")
TAVILY_API_KEY = get_config_value("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = get_config_value("WEATHERSTACK_API_KEY")


@tool
def get_weather_data(city: str) -> str:
    """Fetch current weather information for a city, including temperature,
    weather description, and humidity."""
    if not WEATHERSTACK_API_KEY:
        return "Weather service is not configured: WEATHERSTACK_API_KEY is missing."

    try:
        response = requests.get(
            "https://api.weatherstack.com/current",
            params={"access_key": WEATHERSTACK_API_KEY, "query": city},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()

        # Weatherstack can return an API error in JSON even when HTTP is successful.
        if "error" in data:
            error_info = data["error"].get("info", "Unknown Weatherstack error.")
            return f"Weather service error: {error_info}"

        current = data.get("current")
        location = data.get("location")
        if not current:
            return f"Could not find current weather information for {city}."

        resolved_city = location.get("name", city) if location else city
        country = location.get("country", "") if location else ""
        description = (current.get("weather_descriptions") or ["Not available"])[0]

        return (
            f"City: {resolved_city}, {country}\n"
            f"Temperature: {current.get('temperature', 'N/A')}°C\n"
            f"Weather: {description}\n"
            f"Humidity: {current.get('humidity', 'N/A')}%"
        )
    except requests.RequestException as exc:
        return f"Unable to reach the weather service: {exc}"
    except (ValueError, KeyError, TypeError) as exc:
        return f"Could not process the weather response: {exc}"


@st.cache_resource(show_spinner=False)
def build_agent(groq_key: str, tavily_key: str):
    """Build the LangChain agent once per app process."""
    search_tool = TavilySearch(
        max_results=2,
        tavily_api_key=tavily_key,
    )

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=groq_key,
    )

    return create_agent(
        model=llm,
        tools=[search_tool, get_weather_data],
        system_prompt=(
            "You are InfoPilot, a helpful and accurate assistant. "
            "Use the web search tool when the user asks for current facts, "
            "recent information, or research. Use the weather tool when the "
            "user asks about current weather. Do not invent tool results. "
            "Explain clearly and mention uncertainty when relevant."
        ),
    )


# Sidebar
with st.sidebar:
    st.markdown("# 🧭 InfoPilot AI")
    st.caption("Your intelligent search & weather assistant")
    st.divider()
    st.markdown("### Available tools")
    st.markdown("- 🔎 **Tavily Search** — web research")
    st.markdown("- 🌦️ **Weatherstack** — current weather")
    st.markdown("- 🧠 **Groq LLM** — response generation")
    st.divider()
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.agent_messages = []
        st.rerun()
    st.caption("Built with LangChain, Groq and Streamlit")

# Main page
st.title("🧭 InfoPilot AI")
st.markdown(
    "Ask questions, search the web, or check the current weather. "
    "InfoPilot chooses the right tool and generates a response."
)

if not all([GROQ_API_KEY, TAVILY_API_KEY, WEATHERSTACK_API_KEY]):
    missing = [
        name for name, value in [
            ("GROQ_API_KEY", GROQ_API_KEY),
            ("TAVILY_API_KEY", TAVILY_API_KEY),
            ("WEATHERSTACK_API_KEY", WEATHERSTACK_API_KEY),
        ] if not value
    ]
    st.warning(
        "Add the following API key(s) to your `.env` file before chatting: "
        + ", ".join(missing)
    )
    st.code(
        "GROQ_API_KEY=your_groq_api_key\n"
        "TAVILY_API_KEY=your_tavily_api_key\n"
        "WEATHERSTACK_API_KEY=your_weatherstack_api_key",
        language="bash",
    )
    st.stop()

# Keep display history separate from LangChain's full message history.
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []

# Render previous messages.
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything or check the weather..."):
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        agent = build_agent(GROQ_API_KEY, TAVILY_API_KEY)

        with st.chat_message("assistant"):
            with st.spinner("InfoPilot is thinking..."):
                input_messages = st.session_state.agent_messages + [
                    {"role": "user", "content": prompt}
                ]
                result = agent.invoke({"messages": input_messages})

                # Save the complete LangChain message sequence for follow-up turns.
                st.session_state.agent_messages = result["messages"]

                final_message = result["messages"][-1]
                answer = final_message.content
                if isinstance(answer, list):
                    answer = "\n".join(
                        item.get("text", str(item)) if isinstance(item, dict) else str(item)
                        for item in answer
                    )
                answer = str(answer) if answer else "I couldn't generate a response."
            st.markdown(answer)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as exc:
        error_message = (
            "Sorry, something went wrong while generating the response. "
            "Please check your API keys, package versions, and network connection.\n\n"
            f"**Technical details:** `{exc}`"
        )
        with st.chat_message("assistant"):
            st.error(error_message)
        st.session_state.chat_history.append(
            {"role": "assistant", "content": error_message}
        )
