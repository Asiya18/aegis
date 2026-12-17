"""Try the tool-enabled agent directly from the command line."""

from agent import run_agent


if __name__ == "__main__":
    question = input("Ask Aegis: ")
    print(run_agent(question))

