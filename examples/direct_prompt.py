"""Send a prompt directly to Ollama without using agent tools."""

from service import ask_llm


if __name__ == "__main__":
    prompt = input("Prompt: ")
    print(ask_llm(prompt))

