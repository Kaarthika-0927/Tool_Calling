
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from langchain_community.agent_toolkits import SQLDatabaseToolkit

from database import db

load_dotenv()


# ----------------------------------
# INITIALIZE GEMINI
# ----------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# ----------------------------------
# EXTRACT NORMAL TEXT FROM RESPONSE
# ----------------------------------

def extract_text(message):

    content = message.content

    # If content is already a string
    if isinstance(content, str):
        return content

    # If content is a list of blocks
    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict):

                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

            elif hasattr(block, "text"):

                text_parts.append(block.text)

        return "\n".join(text_parts)

    return str(content)


# ----------------------------------
# TOOL 1: WEB SEARCH
# ----------------------------------

tavily_tool = TavilySearch(
    max_results=5
)

web_agent = create_agent(
    model=llm,
    tools=[tavily_tool],
    system_prompt="""
    You are a web search assistant.

    Your job is to answer questions using
    information from external websites.

    Instructions:

    1. Use Tavily to search the web.
    2. Read and understand the search results.
    3. Provide a clear and accurate answer.
    4. Include source URLs whenever available.
    5. Never invent information.
    """
)


def search_web(question):

    result = web_agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    final_message = result["messages"][-1]

    return extract_text(final_message)


# ----------------------------------
# TOOL 2: DATABASE CALLING
# ----------------------------------

sql_toolkit = SQLDatabaseToolkit(
    db=db,
    llm=llm
)

sql_tools = sql_toolkit.get_tools()


db_agent = create_agent(
    model=llm,
    tools=sql_tools,
    system_prompt="""
    You are a PostgreSQL database assistant.

    You have access to the students table.

    Your task is to answer user questions
    using information from the database.

    Instructions:

    1. Understand the user's question.
    2. Inspect the available database tables.
    3. Generate the appropriate SQL query.
    4. Execute the query using the provided tools.
    5. Explain the retrieved results clearly.
    6. Present answers in simple, readable language.
    7. Use numbered lists or bullet points when appropriate.
    8. Never display JSON metadata or internal signatures.

    Security rules:

    - Only perform SELECT queries.
    - Never insert, update or delete records.
    - Never create or drop tables.
    - Never access tables outside the configured database tables.
    - Limit query results to 10 rows.
    - If information is unavailable, say so.
    """
)


def search_database(question):

    result = db_agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    final_message = result["messages"][-1]

    return extract_text(final_message)
