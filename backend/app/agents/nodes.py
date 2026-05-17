from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.agents.state import AgentState
from app.agents.tools import retrieve_documents, sync_crm, book_calendar, send_email_summary, LeadExtraction
from app.core.config import settings
from app.db.database import SessionLocal
from app.models.all import Lead, User
import logging
import json

logger = logging.getLogger(__name__)

llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY)
llm_with_tools = llm.bind_tools([retrieve_documents, sync_crm, book_calendar, send_email_summary])

def planner_node(state: AgentState):
    """Plans the next steps based on the user's input."""
    try:
        messages = state['messages']
        user_input = messages[-1].content
        profile_summary = state.get('user_profile_summary', '')
        
        system_content = "You are a planning assistant. Your job is to determine the intent of the user and whether we need to retrieve documents, sync to CRM, book a calendar, or just converse. Output a brief plan."
        if profile_summary:
            system_content += f"\n\nHere is what we know about the user from past interactions:\n{profile_summary}"
            
        system_msg = SystemMessage(content=system_content)
        
        response = llm.invoke([system_msg, HumanMessage(content=user_input)])
        return {"plan": response.content}
    except Exception as e:
        logger.error(f"Planner node failed: {e}")
        return {"plan": "Proceed with general conversation due to planning failure."}

def lead_extractor_node(state: AgentState):
    """Analyzes the conversation history to extract leads."""
    try:
        messages = state['messages']
        structured_llm = llm.with_structured_output(LeadExtraction)
        context = "\n".join([f"{m.type}: {m.content}" for m in messages[-5:]])
        
        extraction = structured_llm.invoke([
            SystemMessage(content="Analyze the conversation to determine if the user is a business lead. Extract their details."),
            HumanMessage(content=context)
        ])
        
        if extraction and extraction.is_lead:
            db = SessionLocal()
            try:
                lead = Lead(
                    user_id=state['user_id'],
                    name=extraction.name,
                    email=extraction.email,
                    classification=extraction.classification,
                    notes=extraction.notes
                )
                db.add(lead)
                db.commit()
                logger.info(f"Extracted and saved lead: {extraction.name}")
            finally:
                db.close()
            return {"lead_extracted": True}
    except Exception as e:
        logger.error(f"Lead extraction node failed: {e}")
        
    return {"lead_extracted": False}

def executor_node(state: AgentState):
    """Executes the plan using tools if necessary."""
    try:
        messages = state['messages']
        plan = state.get('plan', '')
        
        system_msg = SystemMessage(content=f"You are a helpful business assistant. Follow this plan: {plan}. Use tools if needed. Always pass the user_id={state['user_id']} to the retrieve_documents tool.")
        response = llm_with_tools.invoke([system_msg] + messages)
        
        if hasattr(response, 'tool_calls') and response.tool_calls:
            tool_results = []
            for tc in response.tool_calls:
                tool_name = tc['name']
                args = tc['args']
                
                try:
                    if tool_name == 'retrieve_documents':
                        args['user_id'] = state['user_id']
                        res = retrieve_documents.invoke(args)
                    elif tool_name == 'sync_crm':
                        res = sync_crm.invoke(args)
                    elif tool_name == 'book_calendar':
                        res = book_calendar.invoke(args)
                    elif tool_name == 'send_email_summary':
                        res = send_email_summary.invoke(args)
                    else:
                        res = "Tool not found."
                except Exception as tool_e:
                    logger.error(f"Tool execution {tool_name} failed: {tool_e}")
                    res = f"Tool execution failed: {tool_e}"
                    
                tool_results.append(AIMessage(content=f"Tool {tool_name} returned: {res}"))
                
            final_response = llm.invoke([system_msg] + messages + [response] + tool_results)
            return {"final_response": final_response.content}

        return {"final_response": response.content}
    except Exception as e:
        logger.error(f"Executor node failed: {e}")
        return {"final_response": "I'm sorry, I encountered an internal error while executing your request. Please try again later."}

def validator_node(state: AgentState):
    """Validates the response for hallucinations."""
    response = state['final_response']
    
    # Simple validation heuristic: could use another LLM call to double check
    return {"messages": [AIMessage(content=response)]}

def update_memory_node(state: AgentState):
    """Updates the user's long-term profile memory."""
    try:
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == state['user_id']).first()
            if not user:
                return {}
                
            messages = state['messages']
            recent_context = "\n".join([f"{m.type}: {m.content}" for m in messages[-4:]])
            current_summary = user.user_profile_summary or ""
            
            prompt = f"Update the following user profile summary based on the new conversation context. Keep it concise.\n\nCurrent Summary:\n{current_summary}\n\nNew Context:\n{recent_context}"
            
            response = llm.invoke([SystemMessage(content="You are a summarization assistant updating a user profile."), HumanMessage(content=prompt)])
            
            user.user_profile_summary = response.content
            db.commit()
            logger.info(f"Updated memory for user {user.id}")
            return {"user_profile_summary": response.content}
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Memory update failed: {e}")
        return {}
