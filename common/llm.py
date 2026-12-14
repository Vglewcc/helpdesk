import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
MODEL = os.getenv("MODEL", "gpt-4o-mini")

def get_client() -> OpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Thieu OPENAI_API_KEY")
    return OpenAI(api_key=key, base_url=os.getenv("OPENAI_BASE_URL") or None)

def tool_schema(name,description,properties):
    """Mo ta tool cho model"""
    return {"type":"function", "function": {"name": name,"description":description,"parameters": {"type":"object","properties":properties,"required": list(properties)}}}

def assistant_msg(reply):
    """model responce -> message de luu vao lich su"""
    msg = {"role":"assistant","content":reply["content"]}
    if reply["tool_calls"]:
        msg["tool_calls"] = [{"id": c["id"], "type":"function", "function":{"name": c["name"], "arguments" : json.dumps(c["args"])}}
        for c in reply["tool_calls"]]
    return msg

def tool_msg(call_id,result):
    """Dong goi observation thanh tin nhan"""
    return {
        "role" : "tool",
        "tool_call_id" : call_id,
        "content" : json.dumps(result,ensure_ascii=False)
    }

def chat(messages, tools=None, json_mode=False):
    """Gửi lịch sử cho model, nhận về {content, tool_calls}."""
    kwargs = {"model": MODEL, "messages": messages}
    if tools:
        kwargs["tools"] = tools 
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    m = get_client().chat.completions.create(**kwargs).choices[0].message
    calls = [{"id": c.id, "name": c.function.name, "args": json.loads(c.function.arguments or "{}")}
             for c in (m.tool_calls or [])]
    return {"content": m.content, "tool_calls": calls}