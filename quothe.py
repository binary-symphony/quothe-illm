import time
import os

from colorama import Fore, Style
from ollama import chat
from ollama import ChatResponse

global ENABLE_DEBUG
ENABLE_DEBUG = False

categories = "Categories: A: General knowledge and casual conversation. B (KEYWORD: GENERATE): Code generation or code-related queries. For other categories, respond with 'A'."
prompt = "Your name is Quothe. Keep responses short, like a conversation, instead of a monologue. Your 'conversational context' is non-binding, do not repeat unless independently justified. Respond to the following request from the user (only responding with what should be said, not including 'quothe:'): "
context = ""

def debugLog(message):
    if ENABLE_DEBUG:
        print(Fore.RED + Style.DIM + "// DEBUG: " + message + Style.RESET_ALL)

def contextualize(type,uINPUT, mINPUT):
    global context
    if type == "user":
        newContext = "\n User input: " + uINPUT
    if type == "master":
        newContext = "\n Your response: " + mINPUT
    if type == "tool":
        newContext = "\n Tool model response to user input (" + uINPUT + "): " + mINPUT
    if type == "default":
        newContext = "\n User input: " + uINPUT + "\n Your response: " + mINPUT
    context += newContext
    
    debugLog("Updated context: " + Fore.YELLOW + context)
    
def query(message):
    prompt = "Classify the query based on the required expertise. Route the query to the appropriate model for a precise response. *Only* output the letter corresponding to the best category (A, B, …). " + categories + " User query: " + message
    debugLog("Querying QUOTHE...")
    result: ChatResponse = chat(model='gemma3:1b', messages=[
    {
        'role': 'user',
        'content': prompt,
        'keep_alive': True
    },
    ])
    return result.message.content

def quotheRequest(message):
    global context
    if context == "":
        context = "=== PAST LOG (NON-BINDING) ==="
    response: ChatResponse = chat(model='gemma3:12b', messages=[
    {
        'role': 'user',
        'content': prompt + "user query: " + message + " past conversation context: " + context,
        'keep_alive': True
    },
    ])
    print("QUOTHE: " + response.message.content)
    contextualize("master", message, response.message.content)
    
def tmRequest(message, category):
    global context
    category = category
    models = {
        "A": "gemma3:12b",
        "B": "starcoder:3b",
    }
    response: ChatResponse = chat(model=models[category], messages=[
    {
        'role': 'user',
        'content': "You are a tool model, under QUOTHE iLLM (integrated large language model). Keep responses as short as possible, especially for code generation. Respond in plain text to the following message: " + message + " past conversation context: " + context,
        'keep_alive': True
    },
    ])
    contextualize("tool", message, response.message.content)
    
def request():
    debugLog("Requesting QUOTHE...")
    message = input("You: ")
    contextualize("user", message, "")
    res = query(message).strip().upper()
    debugLog("Routed to category " + res)
    if res != "A":
        tmRequest(message,res)
        print(Fore.RED + "Switching to: Starcoder" + Style.RESET_ALL)
    else:
        print(Fore.RED + "Switching to: Gemma" + Style.RESET_ALL)
    quotheRequest(message)
    

os.system('cls' if os.name == 'nt' else 'clear')
while True:
    request()
