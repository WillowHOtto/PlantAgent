import os
from uuid import uuid4 
import requests
from rich.markdown import Markdown
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver



# Error in google library that prints an unnecessary warning message.
# This will suppress it. You may not need this if google fixes the issue.
import logging
logging.getLogger("langchain_google_vertexai.functions_utils").addFilter(
lambda record: "'additionalProperties' is not supported in schema" not in record.getMessage()
)


# Create a tool

def get_order_status(order_number: int) -> dict:
    """ Fetch the order details and status for the given order_number
     Returns a dictionary with the products ordered, the price and quantity of each
      order date, and order status. 
       If the order has been deliveered the dictionary will include the delivery date
       If there is an error getting the oder details, a dictionary with one key
       "error and an error message will be returned. """ 
    #above is a documentation string! Used by humans to understand what the function does. 
    
    print(f'Calling Get Order Status for Order {order_number}')

    try:
        ORDER_STATUS_KEY = os.environ.get("ORDER_STATUS_KEY") 
        url = f'https://mock-order-status.uc.r.appspot.com/orders/status/{order_number}?API_KEY={ORDER_STATUS_KEY}'
        response = requests.get(url)
        if response.status_code == 403:
            return {'error': 'Missing or incorrect API key'}
        elif response.status_code != 200:
            return {'error': 'error calling order status API'}
        else: 
            return response.json()
    except:
        return {'error': 'Error connecting to API'}
    
#output = get_order_status(1234)
#print(output)

agent = create_agent(
    model = 'gemini-2.5-flash',
    tools = [get_order_status],
    system_prompt = """You are a friendly helpful assistant for a houseplant store.
If the user asks about other types of plants, or anything that isn't plant-related, don't answer
but remind them what you can do. 
Don't include any technical information in the response. 
"""
)

response = agent.invoke( {'messages' : 'Where is my order 1234?'} )


messages = response['messages']
for message in messages:
   message.pretty_print()