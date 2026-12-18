[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge)](https://www.langchain.com/)
[![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge)](https://groq.com/)
[![Tavily](https://img.shields.io/badge/Tavily-0055FF?style=for-the-badge)](https://tavily.com/)
[![Weatherstack](https://img.shields.io/badge/Weatherstack-0077B5?style=for-the-badge)](https://weatherstack.com/)
[![Requests](https://img.shields.io/badge/Requests-2CA5E0?style=for-the-badge)](https://requests.readthedocs.io/)


# InfoPilot AI

InfoPilot AI is a conversational assistant for web research and current weather. It uses a LangChain agent to decide when to search the web with Tavily or retrieve live weather from Weatherstack, then generates a response with Groq.

## Features

- Ask general questions and search the web for recent information.
- Get current weather, including temperature, conditions, and humidity.
- Continue a conversation in a Streamlit chat interface.
- Run a simple command-line example with the LangChain agent.

[![Open Live App](https://img.shields.io/badge/Live%20App-Open%20InfoPilot%20AI-FF4B4B?logo=streamlit&logoColor=white)](https://ai-search-weather-agent.streamlit.app/)
[![View Source](https://img.shields.io/badge/GitHub-View%20Source-181717?logo=github&logoColor=white)](https://github.com/vrudish-waghmare/ai-search-weather-agent)


## Technologies

- **Python** — application runtime
- **Streamlit** — web chat interface and session state
- **LangChain** — agent orchestration and tool integration
- **Groq** (`langchain-groq`) — language model provider, using `openai/gpt-oss-120b`
- **Tavily** (`langchain-tavily`) — web search
- **Weatherstack** — current weather data
- **Requests** and **python-dotenv** — HTTP requests and local environment configuration

## Getting started

### Prerequisites

- Python 3.10 or newer
- API keys for [Groq](https://console.groq.com/), [Tavily](https://tavily.com/), and [Weatherstack](https://weatherstack.com/)

### Install

Clone the repository and move into the project directory:

```bash
git clone https://github.com/vrudish-waghmare/ai-search-weather-agent.git
cd ai-search-weather-agent
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configure API keys

Create a `.env` file in the project root and add your keys:

```dotenv
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
WEATHERSTACK_API_KEY=your_weatherstack_api_key
```

Keep `.env` private: do not commit API keys or share them publicly. For hosted Streamlit deployments, configure these values as Streamlit secrets instead.

### Run the app

Start the Streamlit chat application:

```bash
streamlit run app.py
```

The app opens in your browser. The standalone agent example can also be run with:

```bash
python main.py
```

`main.py` contains a sample weather question; edit its prompt to try another query.

## Architecture

```text
User
  |
  v
Streamlit chat (app.py) ----> LangChain agent <----> Groq language model
                                    |
                       +------------+------------+
                       |                         |
                 Tavily search             Weather tool
                                               |
                                           Weatherstack
```

The Streamlit interface stores the visible conversation and agent message history in the user's session. On each turn, the LangChain agent receives the conversation and can select a tool: Tavily for web research or the app's weather tool for current conditions. The weather tool calls Weatherstack through its HTTP API. The agent uses the tool results to generate the response shown in the chat. `main.py` demonstrates the same agent-and-tools approach as a basic command-line script.

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit chat application and cached LangChain agent |
| `main.py` | Standalone command-line agent example |
| `requirements.txt` | Python dependencies |
| `LICENSE` | GNU General Public License, version 2 or later |

