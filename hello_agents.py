import os
from dotenv import load_dotenv
import autogen

load_dotenv()

config_list = [
    {
        "model": os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
        "api_key": os.getenv("AZURE_OPENAI_API_KEY"),
        "base_url": os.getenv("AZURE_OPENAI_ENDPOINT"),
        "api_type": "azure",
        "api_version": os.getenv("AZURE_OPENAI_API_VERSION"),
    }
]

llm_config = {"config_list": config_list}

assistant = autogen.AssistantAgent(
    name="assistant",
    llm_config=llm_config,
)

user_proxy = autogen.UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=3,
    is_termination_msg=lambda msg: "TERMINATE" in msg.get("content", ""),
    code_execution_config={"work_dir": "logs", "use_docker": False},
)

user_proxy.initiate_chat(
    assistant,
    message="Écris une fonction Python qui additionne deux nombres, puis dis TERMINATE.",
)