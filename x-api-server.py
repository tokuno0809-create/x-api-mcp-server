import asyncio
import os
import requests
from requests_oauthlib import OAuth1
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

API_KEY = os.environ.get("X_API_KEY", "")
API_SECRET = os.environ.get("X_API_SECRET", "")
ACCESS_TOKEN = os.environ.get("X_ACCESS_TOKEN", "")
ACCESS_TOKEN_SECRET = os.environ.get("X_ACCESS_TOKEN_SECRET", "")

server = Server("x-api-server")


@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="post_tweet",
            description="Post a tweet to X (Twitter) using X API v2 directly",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The content of your tweet (max 280 characters)",
                        "maxLength": 280,
                    },
                    "reply_to_tweet_id": {
                        "type": "string",
                        "description": "Optional: ID of the tweet to reply to",
                    },
                },
                "required": ["text"],
            },
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "post_tweet":
        auth = OAuth1(API_KEY, API_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
        payload = {"text": arguments["text"]}
        if "reply_to_tweet_id" in arguments:
            payload["reply"] = {
                "in_reply_to_tweet_id": arguments["reply_to_tweet_id"]
            }

        response = requests.post(
            "https://api.twitter.com/2/tweets",
            json=payload,
            auth=auth,
        )

        if response.status_code == 201:
            data = response.json()
            tweet_id = data["data"]["id"]
            return [
                TextContent(
                    type="text",
                    text=f"Tweet posted successfully!\nID: {tweet_id}\nURL: https://x.com/i/web/status/{tweet_id}",
                )
            ]
        else:
            return [
                TextContent(
                    type="text",
                    text=f"Error {response.status_code}: {response.text}",
                )
            ]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
