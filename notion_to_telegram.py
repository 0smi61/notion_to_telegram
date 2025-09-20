import os
import requests
import asyncio
from dotenv import load_dotenv
from telegram import Bot
from telegram.error import TelegramError

# Load environment variables from .env
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
NOTION_DB = os.getenv("NOTION_DB")

bot = Bot(token=BOT_TOKEN)

def fetch_notion_tasks():
    """Fetch tasks from Notion database with timeout and error handling."""
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": "2022-06-28"
    }
    url = f"https://api.notion.com/v1/databases/{NOTION_DB}/query"
    
    try:
        response = requests.post(url, headers=headers, timeout=10)
    except requests.exceptions.Timeout:
        print("❌ Request to Notion API timed out. Check your internet or keys.")
        return []
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while connecting to Notion: {e}")
        return []

    if response.status_code != 200:
        print(f"❌ Failed to fetch Notion data: {response.status_code} {response.text}")
        return []

    data = response.json()
    return data.get("results", [])

async def send_telegram_message(text):
    """Send a message to Telegram chat asynchronously."""
    try:
        await bot.send_message(chat_id=CHAT_ID, text=text)
        print(f"✅ Sent: {text}")
    except TelegramError as e:
        print(f"❌ Failed to send message via Telegram: {e}")

async def main():
    tasks = fetch_notion_tasks()

    if not tasks:
        print("⚠️ No tasks found in Notion database.")
        return

    for task in tasks:
        try:
            name = task["properties"]["Name"]["title"][0]["plain_text"]
            await send_telegram_message(f"Task: {name}")
        except (KeyError, IndexError):
            print("⚠️ Skipped a task with missing 'Name' field.")

if __name__ == "__main__":
    asyncio.run(main())

