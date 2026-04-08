import time
from agents import planner_agent, researcher_agent, analyst_agent, writer_agent
from rag_store import retreive_rag
from tools import fetch_tool, summarize_tool, store_tool
from email_trigger import check_email
from email_sender import send_email_gmail_api


def run_pipeline(task, url):
    task = task[:400]

    plan = planner_agent(task)
    fetched = fetch_tool(url)
    rag = retreive_rag(task)
    research = researcher_agent(task, fetched, rag)
    analysis = analyst_agent(research)
    summary = summarize_tool(analysis)
    store_tool(summary)
    final_report = writer_agent(summary)

    return final_report


def manual_mode():
    print("Enter task:")
    task = input("> ")

    print("Enter URL:")
    url = input("> ")

    result = run_pipeline(task, url)
    print("\n=== FINALE REPORT ===\n")
    print(result)


def email_mode():
    print("Email agent running... waiting for new emails...\n")

    while True:
        new = check_email()
        if new:
            body = new["body"][:500]
            task = new["subject"] + "\n" + body
            sender = new["from"]

            run_pipeline(task, "https://example.com")

            send_email_gmail_api(
                sender,
                "Message received",
                "Thanks! Your message has been received and processed.",
            )

            print(f"Replied to {sender}\n")

        time.sleep(5)


if __name__ == "__main__":
    print("Choose mode:")
    print("1. Manual Input Mode")
    print("2. Email Trigger Mode")

    mode = input("> ")
    if mode == "1":
        manual_mode()
    else:
        email_mode()
