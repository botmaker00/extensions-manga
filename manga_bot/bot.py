import os
import uuid
import re
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from scrapers import search_all, get_scraper_by_url
from pdf_generator import create_pdf

# Initialize your bot with API_ID, API_HASH, and BOT_TOKEN.
# They should ideally be fetched from environment variables.
API_ID = os.environ.get("API_ID", "1234567")
API_HASH = os.environ.get("API_HASH", "your_api_hash")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "your_bot_token")

app = Client("manga_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# In-memory store for states (use a proper DB in production)
user_data = {}

@app.on_message(filters.command("start"))
async def start_command(client, message):
    await message.reply("Hello! I am a Manga/Manhwa Downloader Bot.\nUse `/search <manga name>` to find and download manga in PDF format.")

@app.on_message(filters.command("search"))
async def search_command(client, message):
    if len(message.command) < 2:
        await message.reply("Please provide a manga name. Example: `/search Solo Leveling`")
        return

    query = " ".join(message.command[1:])
    msg = await message.reply(f"Searching for '{query}' across all supported sources. This may take a moment...")

    results = search_all(query)

    if not results:
        await msg.edit("No results found.")
        return

    # Store results to reference them by a short ID
    search_id = str(uuid.uuid4())[:8]
    user_data[search_id] = results

    buttons = []
    # Display top 10 results max
    for i, res in enumerate(results[:10]):
        btn_text = f"[{res['source']}] {res['title'][:30]}"
        buttons.append([InlineKeyboardButton(btn_text, callback_data=f"manga_{search_id}_{i}")])

    reply_markup = InlineKeyboardMarkup(buttons)
    await msg.edit("Select a manga:", reply_markup=reply_markup)

@app.on_callback_query(filters.regex(r"^manga_"))
async def on_manga_selected(client, callback_query: CallbackQuery):
    data = callback_query.data.split("_")
    search_id = data[1]
    index = int(data[2])

    results = user_data.get(search_id)
    if not results:
        await callback_query.answer("Session expired. Please search again.", show_alert=True)
        return

    selected_manga = results[index]
    url = selected_manga['url']

    await callback_query.message.edit("Fetching chapters...")

    scraper = get_scraper_by_url(url)
    if not scraper:
        await callback_query.message.edit("Error: Scraper for this source not found.")
        return

    try:
        chapters = scraper.get_chapters(url)
    except Exception as e:
        await callback_query.message.edit(f"Failed to fetch chapters: {e}")
        return

    if not chapters:
        await callback_query.message.edit("No chapters found.")
        return

    chapter_id = str(uuid.uuid4())[:8]
    user_data[chapter_id] = {'chapters': chapters, 'scraper_url': url}

    buttons = []
    # Show first 15 chapters (usually latest)
    for i, chap in enumerate(chapters[:15]):
        buttons.append([InlineKeyboardButton(chap['title'][:40], callback_data=f"chap_{chapter_id}_{i}")])

    reply_markup = InlineKeyboardMarkup(buttons)
    await callback_query.message.edit(f"Chapters for **{selected_manga['title']}**:\n(Showing up to 15 chapters)", reply_markup=reply_markup)

@app.on_callback_query(filters.regex(r"^chap_"))
async def on_chapter_selected(client, callback_query: CallbackQuery):
    data = callback_query.data.split("_")
    chapter_id = data[1]
    index = int(data[2])

    chap_data = user_data.get(chapter_id)
    if not chap_data:
        await callback_query.answer("Session expired. Please search again.", show_alert=True)
        return

    chapters = chap_data['chapters']
    selected_chap = chapters[index]
    url = selected_chap['url']

    scraper = get_scraper_by_url(chap_data['scraper_url'])
    if not scraper:
        await callback_query.answer("Error: Scraper not found.", show_alert=True)
        return

    await callback_query.message.edit("Fetching images...")

    try:
        images = scraper.get_images(url)
    except Exception as e:
        await callback_query.message.edit(f"Failed to fetch images: {e}")
        return

    if not images:
        await callback_query.message.edit("No images found in this chapter.")
        return

    await callback_query.message.edit(f"Found {len(images)} images. Generating PDF...")

    os.makedirs("downloads", exist_ok=True)

    safe_title = re.sub(r'[\\/*?:"<>|]', "", selected_chap['title'])
    pdf_filename = f"downloads/{safe_title}_{str(uuid.uuid4())[:8]}.pdf"

    success = create_pdf(images, pdf_filename, url)

    if success:
        await callback_query.message.edit("PDF generated. Uploading...")
        await client.send_document(
            chat_id=callback_query.message.chat.id,
            document=pdf_filename,
            caption=f"**{selected_chap['title']}**\nDownloaded via Manga Bot"
        )
        await callback_query.message.delete()

        # Clean up
        if os.path.exists(pdf_filename):
            os.remove(pdf_filename)
    else:
        await callback_query.message.edit("Failed to generate PDF.")

if __name__ == "__main__":
    print("Bot is starting...")
    app.run()
