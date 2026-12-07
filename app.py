import os
from pathlib import Path
import streamlit as st
from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool

OUTPUT_FILE = Path("answers.txt")


def validate_env_keys() -> list[str]:
    """Check required API keys from environment variables without exposing values."""
    missing = []
    if not os.getenv("OPENAI_API_KEY"):
        missing.append("OPENAI_API_KEY")
    if not os.getenv("SERPER_API_KEY"):
        missing.append("SERPER_API_KEY")
    return missing


def run_support_crew(query: str) -> dict[str, str]:
    """Run the 3-agent sequential CrewAI workflow and persist results to answers.txt."""
    search_tool = SerperDevTool()

    assistant = Agent(
        role="Assistant",
        goal="Answer the customer's query directly and clearly using your own knowledge.",
        backstory=(
            "You are a knowledgeable customer support assistant who gives clear, "
            "helpful direct answers from your own knowledge without relying on web search."
        ),
        verbose=False,
    )

    web_search_assistant = Agent(
        role="Web Search Assistant",
        goal="Search the web for the customer's query and provide an accurate answer from search results.",
        backstory=(
            "You are a thorough research assistant who uses web search to find current, "
            "accurate customer support steps, policies, or solutions."
        ),
        tools=[search_tool],
        verbose=False,
    )

    entry_agent = Agent(
        role="Entry Agent",
        goal=(
            "Write the query, Assistant answer, and Web Search Assistant answer into answers.txt, "
            "and return both answers clearly."
        ),
        backstory=(
            "You are a careful documentation and handoff specialist. You record the query "
            "and both answers accurately into answers.txt and present both answers clearly."
        ),
        verbose=False,
    )

    direct_answer_task = Task(
        description=(
            f"Customer Query: {query}\n\n"
            "Answer this query directly from your own knowledge in a clear, helpful tone."
        ),
        expected_output="A clear direct answer from the Assistant's own knowledge.",
        agent=assistant,
    )

    web_search_task = Task(
        description=(
            f"Customer Query: {query}\n\n"
            "Search the web for this query and provide a helpful answer based on the search results."
        ),
        expected_output="A well-structured answer based on web search results.",
        agent=web_search_assistant,
    )

    save_and_return_task = Task(
        description=(
            f"Customer Query: {query}\n\n"
            "Using the outputs from the Assistant and Web Search Assistant:\n"
            f"1. Write the query, Answer 1 (Assistant), and Answer 2 (Web Search Assistant) "
            f"into '{OUTPUT_FILE}' (overwriting previous contents so the latest run is cleanly saved).\n"
            "2. Return both answers clearly in your final response, labeled as:\n"
            "ASSISTANT ANSWER:\n<answer 1>\n\n"
            "WEB SEARCH ANSWER:\n<answer 2>"
        ),
        expected_output=(
            "Confirmation that answers.txt was updated along with both ASSISTANT ANSWER and WEB SEARCH ANSWER."
        ),
        context=[direct_answer_task, web_search_task],
        agent=entry_agent,
    )

    crew = Crew(
        agents=[assistant, web_search_assistant, entry_agent],
        tasks=[direct_answer_task, web_search_task, save_and_return_task],
        process=Process.sequential,
        verbose=False,
    )

    crew.kickoff()

    # Read task outputs directly so both answers are reliably available in the UI
    assistant_answer = (
        direct_answer_task.output.raw if direct_answer_task.output else ""
    )
    web_search_answer = (
        web_search_task.output.raw if web_search_task.output else ""
    )

    # Ensure answers.txt contains the exact query and both answers cleanly formatted
    file_content = (
        f"QUERY:\n{query}\n\n"
        f"ASSISTANT ANSWER:\n{assistant_answer}\n\n"
        f"WEB SEARCH ANSWER:\n{web_search_answer}\n"
    )
    OUTPUT_FILE.write_text(file_content, encoding="utf-8")

    return {
        "assistant_answer": assistant_answer,
        "web_search_answer": web_search_answer,
        "saved_file": str(OUTPUT_FILE.resolve()),
    }


def main() -> None:
    st.set_page_config(
        page_title="Multi-Agent Customer Support",
        page_icon="🎧",
        layout="wide",
    )
    st.title("Multi-Agent Customer Support (CrewAI + Streamlit)")
    st.caption(
        "Sequential pipeline: Assistant → Web Search Assistant → Entry Agent (saves to answers.txt)"
    )

    missing_keys = validate_env_keys()
    if missing_keys:
        st.error(
            f"Missing environment variable(s): {', '.join(missing_keys)}. "
            "Set them in your terminal before running Streamlit."
        )

    query = st.text_input(
        "Enter your customer support query or task",
        placeholder="e.g., How do I reset my password?",
    )

    if st.button("Run Support Crew", type="primary", disabled=bool(missing_keys)):
        if not query.strip():
            st.warning("Please enter a query before running the crew.")
            return

        with st.spinner(
            "Running sequential crew: Assistant → Web Search Assistant → Entry Agent..."
        ):
            try:
                output = run_support_crew(query.strip())
            except Exception as exc:
                st.error(f"Error while running the crew: {exc}")
                return

        st.success(f"Saved query and both answers to `{output['saved_file']}`.")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("1. Assistant Answer")
            st.write(output["assistant_answer"])

        with col2:
            st.subheader("2. Web Search Assistant Answer")
            st.write(output["web_search_answer"])


if __name__ == "__main__":
    main()