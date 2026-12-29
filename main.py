
import asyncio
import base64
from urllib.parse import quote
from playwright.async_api import async_playwright

# ---------------- CONFIGURATION ----------------

FILE_PATH = "text.txt"
DELAY = 3

TELEGRAM_URL = "https://web.telegram.org/k/"
GOOGLE_IMAGES = "https://www.google.com/search?tbm=isch&q="
GOOGLE_SEARCH = "https://www.google.com/search?q="
THEME = " "
# ------------------------------------------------


def read_messages():
    with open(FILE_PATH, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


async def copy_image_to_clipboard(telegram_page, image_bytes):

    encoded = base64.b64encode(image_bytes).decode("ascii")

    await telegram_page.evaluate("""
        async (encoded) => {

            const binary = atob(encoded);
            const bytes = new Uint8Array(binary.length);

            for (let i = 0; i < binary.length; i++) {
                bytes[i] = binary.charCodeAt(i);
            }

            const blob = new Blob(
                [bytes],
                { type: "image/png" }
            );

            await navigator.clipboard.write([
                new ClipboardItem({
                    "image/png": blob
                })
            ]);
        }
    """, encoded)



async def search_first_image(search_page, query):
    url = GOOGLE_IMAGES + quote(query) + THEME 
    print(f"Searching image: {query}")

    await search_page.goto(url, wait_until="domcontentloaded")
    await search_page.wait_for_timeout(4000)

    # Find the Google Images results container
    # Find Google Images result containers
    images = search_page.locator('img[id^="dimg_"]:visible')

    await images.first.wait_for(state="visible", timeout=20000)

    for i in range(await images.count()):
        image = images.nth(i)

        try:
            dimensions = await image.evaluate("""
                img => ({
                    width: img.naturalWidth,
                    height: img.naturalHeight,
                    complete: img.complete
                })
            """)

            if dimensions["complete"] and dimensions["width"] >= 100 and dimensions["height"] >= 100:
                print("Selected:", await image.get_attribute("id"))
                return await image.screenshot()

        except Exception:
            continue

    raise Exception("No suitable image found")


GEMINI_URL = "https://gemini.google.com/app"

async def search_description(description_page, query):

    await description_page.goto(GEMINI_URL, wait_until="domcontentloaded")
    await description_page.wait_for_timeout(3000)

    # Find Gemini prompt input
    prompt_box = description_page.locator(
        'div[contenteditable="true"][role="textbox"]'
    ).last

    await prompt_box.wait_for(state="visible", timeout=30000)

    # PLACE YOUR PROMPT HERE
    prompt = f"""  {query}  """

    await prompt_box.fill(prompt)
    await prompt_box.press("Enter")

    # Wait for Gemini response
    await description_page.wait_for_timeout(10000)

    # Get the latest response
    responses = description_page.locator("model-response")
    await responses.last.wait_for(state="visible", timeout=60000)

    description = await responses.last.locator(
        ".markdown"
    ).inner_text()

    description = description.replace("Gemini said", "").strip()

    # Remove website/source lines at the end
    description = description.split("\n")[0].strip()

    return description.strip()


async def get_message_box(telegram_page):

    message_box = telegram_page.locator(
        '[data-chat-input-editor="tiptap"]'
    )

    await message_box.wait_for(
        state="visible",
        timeout=15000
    )

    print("Telegram message input found!")

    return message_box

async def send_photo_with_caption(telegram_page, image_bytes, caption):

    # Find message input
    message_box = await get_message_box(telegram_page)

    # Copy image into clipboard
    await copy_image_to_clipboard(telegram_page, image_bytes)

    # Paste image
    await message_box.click()
    await telegram_page.keyboard.press("Control+v")

    await telegram_page.wait_for_timeout(3000)

    # Find caption editor
    editors = telegram_page.locator('[contenteditable="true"]:visible')

    print("Caption editors:", await editors.count())

    if await editors.count() == 0:
        raise Exception("Caption editor not found.")

    caption_box = editors.last

    await caption_box.fill(caption)
    await telegram_page.wait_for_timeout(1000)

    await caption_box.press("Enter")

    print(f"Sent: {caption}")

async def open_telegram_chat(telegram_page):
    await telegram_page.goto(TELEGRAM_URL)
    await telegram_page.wait_for_timeout(5000)

    input("Log in and go to the chat, then press ENTER...")


async def main():

    messages = read_messages()

    if not messages:
        print("No messages found in text file.")
        return

    print(f"Found {len(messages)} search queries.")

    async with async_playwright() as p:

        context = await p.chromium.launch_persistent_context(
            user_data_dir="./telegram_profile",
            headless=False,
            permissions=[
                "clipboard-read",
                "clipboard-write"
            ]
        )

        # Open Google Images FIRST
        search_page = (
            context.pages[0]
            if context.pages
            else await context.new_page()
        )

        description_page = await context.new_page()

        # Open Telegram in another tab, but do not select chat yet
        telegram_page = await context.new_page()

        successful = 0
        failed = 0

        # Open Telegram and select recipient once
        await open_telegram_chat(telegram_page)

        for index, query in enumerate(messages, start=1):

            print(f"\nProcessing {index}/{len(messages)}")

            try:
                # 1. Search and capture image
                image_bytes = await search_first_image(
                    search_page,
                    query
                )
                description = await search_description(
                    description_page,
                    query
                )

                caption = f"{query}\n{description}"

                # 2. Switch to Telegram and copy image
                await copy_image_to_clipboard(
                    telegram_page,
                    image_bytes
                )

                # 3. Send image with caption
                await send_photo_with_caption(
                    telegram_page,
                    image_bytes,
                    caption
                )

                successful += 1

                print(f"Successfully sent: {query}")

                await asyncio.sleep(DELAY)

            except Exception as error:

                failed += 1

                print(f"Failed: {query}")
                print(f"Reason: {error}")

                input("Fix the issue, then press ENTER to continue...")

        print("\n========== SUMMARY ==========")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")

        input("Press ENTER to close the browser...")

        await context.close()



if __name__ == "__main__":
    asyncio.run(main())
