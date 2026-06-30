import os
import json
import asyncio
import logging
from typing import Any, Dict, List, Optional
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import base64
from email.message import EmailMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gmail-mcp-server")

SCOPES = ['https://mail.google.com/']
CREDS_FILE = os.path.join(os.path.dirname(__file__), "../credentials.json")
TOKEN_FILE = os.path.join(os.path.dirname(__file__), "../token.json")

def get_gmail_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDS_FILE):
                raise FileNotFoundError(f"Missing {CREDS_FILE}. Please follow the setup guide.")
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)


server = Server("mcp-server-gmail")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="list_emails",
            description="List recent emails in the inbox.",
            inputSchema={
                "type": "object",
                "properties": {
                    "max_results": {"type": "integer", "description": "Maximum number of emails to return"}
                }
            },
        ),
        types.Tool(
            name="search_emails",
            description="Search emails matching a query.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Gmail search query (e.g. 'from:amazon')"},
                    "max_results": {"type": "integer"}
                },
                "required": ["query"]
            },
        ),
        types.Tool(
            name="read_email",
            description="Read the full content of a specific email by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "message_id": {"type": "string", "description": "The ID of the email to read"}
                },
                "required": ["message_id"]
            },
        ),
        types.Tool(
            name="send_email",
            description="Send a new email.",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "subject", "body"]
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    logger.info(f"Tool called: {name} with args: {arguments}")
    
    if not arguments:
        arguments = {}

    service = get_gmail_service()

    if name == "list_emails":
        max_results = arguments.get("max_results", 10)
        results = service.users().messages().list(userId='me', maxResults=max_results, q='in:inbox').execute()
        messages = results.get('messages', [])
        
        email_details = []
        for msg in messages:
            msg_id = msg['id']
            message = service.users().messages().get(userId='me', id=msg_id, format='metadata', metadataHeaders=['Subject', 'From']).execute()
            snippet = message.get('snippet', '')
            headers = message.get('payload', {}).get('headers', [])
            
            subject = "No Subject"
            sender = "Unknown"
            for header in headers:
                if header['name'].lower() == 'subject':
                    subject = header['value']
                elif header['name'].lower() == 'from':
                    sender = header['value']
                    
            email_details.append({
                "id": msg_id,
                "threadId": msg['threadId'],
                "snippet": snippet,
                "subject": subject,
                "from": sender
            })
            
        return [types.TextContent(type="text", text=json.dumps(email_details))]
        
    elif name == "search_emails":
        query = arguments.get("query")
        max_results = arguments.get("max_results", 10)
        results = service.users().messages().list(userId='me', q=query, maxResults=max_results).execute()
        messages = results.get('messages', [])
        return [types.TextContent(type="text", text=json.dumps(messages))]
        
    elif name == "read_email":
        msg_id = arguments.get("message_id")
        message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        snippet = message.get('snippet', '')
        return [types.TextContent(type="text", text=json.dumps({"id": msg_id, "snippet": snippet}))]
        
    elif name == "send_email":
        to = arguments.get("to")
        subject = arguments.get("subject")
        body = arguments.get("body")
        
        message = EmailMessage()
        message.set_content(body)
        message['To'] = to
        message['From'] = 'me'
        message['Subject'] = subject
        
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {'raw': encoded_message}
        
        send_message = (service.users().messages().send(userId="me", body=create_message).execute())
        
        return [types.TextContent(type="text", text=f"Email successfully sent. Message ID: {send_message['id']}")]
        
    raise ValueError(f"Unknown tool: {name}")

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-server-gmail",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
