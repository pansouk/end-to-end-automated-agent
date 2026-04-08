from config import client, MODEL_NAME


def ask_claude(prompt: str) -> str:
    res = client.messages.create(
        model=MODEL_NAME,
        max_tokens=120,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    return res.content[0].text


def planner_agent(task: str):
    return ask_claude(
        f"Create a clear 3-step plan for this task. Keep it short:\n{task}"
    )


def researcher_agent(task, fetched, rag):
    return ask_claude(
        f"""
Task:
{task}

Fetched:
{fetched}

RAG:
{rag}

Write 3-4 sentence research note combining everythink.
"""
    )


def analyst_agent(research_note: str):
    return ask_claude(
        f"Turn this research note into 3 bullet points:\n\n{research_note}"
    )


def writer_agent(summary: str):
    return ask_claude(
        f"Write a sort final report in 3 sentences based on this summary:\n\n{summary}"
    )
