from langgraph.graph import StateGraph,START,END
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage,HumanMessage,AIMessage,BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from typing_extensions import TypedDict
import operator
from typing import Annotated,List,Dict
import os
from dotenv import load_dotenv
from langgraph.graph.message import add_messages #Reducer
from langgraph.checkpoint.memory import InMemorySaver

# import environment variable

load_dotenv()

api=os.getenv('GROQ_API_KEY')
print(f'Grok api Key {api} ')

#Create State to pass the messasge into Langraph workflow
class chatState(TypedDict):
    message: Annotated[List[BaseMessage],add_messages]

#LMM model
llm_model = model = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.0,
    max_retries=2,
    # other params...
)

def chat_node(state:chatState)->chatState:
    #Fetch the message
    message=state["message"]
    #Genarate response
    response=llm_model.invoke(message)
    return {"message":response}

#Create StateGraph
graph=StateGraph(chatState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

#create checkpoint 

checkpoint=InMemorySaver()

llm_app=graph.compile(checkpointer=checkpoint)


Config={
    "configurable":{"thread_id":"1"}
}

response=llm_app.invoke(input={"message":"What is PCA"},config=Config)
print(response["message"][-1].content)



