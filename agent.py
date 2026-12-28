from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from tools.preferences import save_memory, search_memory

load_dotenv() 

messages = []
tools = {
    "save_memory": save_memory,
    "search_memory": search_memory
}

with open(r".\prompts\system_prompt.txt", "r", encoding="utf-8") as file:
    messages.append(SystemMessage(file.read()))


model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_tokens=None,
    max_retries=2,
)
llm_with_tools = model.bind_tools([save_memory, search_memory])

while True:
    user_input = input("Say: ").strip()
    
    if user_input == "exit":
        break
    if not user_input:
        continue
    
    messages.append(HumanMessage(user_input))
    
    
    while True:
        response = llm_with_tools.invoke(messages)
        messages.append(response)
    
        if not response.tool_calls:
            print("AI: " + response.text)
            break
        
        for tool_call in response.tool_calls:
            print(f"[tool] {tool_call['name']} {tool_call['args']}")
            messages.append(ToolMessage(content = str(tools[tool_call["name"]].invoke(tool_call["args"])), tool_call_id=tool_call["id"]))
