from langchain_core.messages import HumanMessage


def format_question(user_quest):
    return {"messages": [HumanMessage(content=user_quest)]}
