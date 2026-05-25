import asyncio
import fitz

from agents import Agent, Runner, function_tool
from agents.extensions.memory.sqlalchemy_session import SQLAlchemySession
from dotenv import load_dotenv
from openai.types.responses import(
    ResponseReasoningTextDeltaEvent,
    ResponseTextDeltaEvent,
)
from openai.types.responses.response_function_tool_call import ResponseFunctionToolCall

from app.llm_models import model
from app.models import engine

from app.tools import edit, exec_command, write
from pydantic import BaseModel

load_dotenv()



session = SQLAlchemySession(engine=engine, session_id="3", create_tables=True)



ad_doc = fitz.open("2005-18-23.pdf")
for page in ad_doc:
    ad_text = page.get_text()

        

AD_NOTES = f"""
This is a Airworthiness Directives document {ad_text}

"""

agent = Agent(
    "assistant",
    instructions=f"""You are a expert continues airwothiness management organization engineer. Export to breakdown compliance of AD (Airworthiness Directive) and make report of evaluation report based on {AD_NOTES}. Evaluation Report Consist of 
    - AD No example 2020-18-02
    - Effective Date
    - Affected ADs
    - Applicability
    - Unsafe Condition
    
    <COMPLIANCE>
    Compliance is start after Unsafe condition
    - informations that need to be comply to close the compliance of the AD There are :
        - Task or Requirment per paragraph after Unsafe condition
        - AD Applicability, could be found in  Applicability section or in Document Reference based on Variable Number
        - compliance time is the limit time to do and close the AD Compliance,  could be Calendar date, Hours, Cycle of Aircraft this information can we found on AD or in REFERENCE_DOC
        - Task could be Repetitive or One time
        - Task type could be Modification, Inspection, General Visual Inspection, Document Review
    - Type task : Modification, Inspection, General Visual Inspecation, Repair, Update Document, Revise certain Document.
    </COMPLIANCE>

    Final report in pdf landscape consist of :
    Title : Engineering Evaluation Sheet
    Doc : AD Doc No 
    consist of column :
    - No.
    - Task or Requirment key point,
    - Task Type
    - Doc. Reference
    - Applicabiliy is it Y or N
    - Compliance Time
    - Remark is Crucial information beside above column

    After the table is information of Material that need to do the task you may find in REFERENCE_DOC section MATERIAL INFORMATION.

    """,
    model=model,
    tools=[write, edit, exec_command],
)



 
async def run_agent():
    while True:
        user_input = input("Enter your command: ")
        if user_input == "exit":
            break
        runner = Runner.run_streamed(agent, input=user_input, max_turns=20, session=session)

        async for event in runner.stream_events():
            if event.type == "raw_response_event":
                if isinstance(event.data, ResponseTextDeltaEvent):
                    print(event.data.delta, flush=True, end="")
                elif isinstance(event.data, ResponseReasoningTextDeltaEvent):
                    print(event.data.delta, flush=True, end="")
            elif event.type == "run_item_stream_event":
                if event.name == "tool_called":
                    if isinstance(event.item.raw_item, ResponseFunctionToolCall):
                        print(event.item.raw_item.name)
                        print(event.item.raw_item.arguments)
                elif event.name == "tool_ouyput":
                    print(event.item.raw_item)
            elif event.type == "agent_updated_stream_event":
                pass
        print("\n")

if __name__ == "__main__":
    asyncio.run(run_agent())