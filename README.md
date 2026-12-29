# Telegram Automation

A Python automation project that searches for images using Google Images, generates short descriptions using Google Gemini, and automatically sends images with captions to a selected Telegram chat using Playwright.

## How It Works

1. **Add THEME:** Decide the theme or topic for your image collection.
2. **Add PROMPT:** Set your custom prompt inside the Gemini description function to guide how descriptions should be generated.
3. Add names or search queries related to your theme, one per line, in `text.txt`.
4. Run `main.py` to start the automation.
5. Playwright opens the browser and accesses Google Images, Gemini, and Telegram.
6. Log in to Gemini and Telegram if required.
7. Open the specific Telegram chat where you want to send the images.
8. Press `ENTER` in the terminal to begin processing.
9. Playwright searches Google Images for the first query and selects a suitable image.
10. Opens Gemini, submits the predefined prompt and generates a short description.
11. Combines the original query and generated description into a two-line caption.
12. Copies the image, switches to Telegram, and sends it with the caption.
13. Repeats the process for all remaining queries.
14. Displays a final summary of successful and failed operations.

**Adjust the Gemini response waiting time** if the generated description appears incomplete. Increase the waiting time to allow Gemini to finish generating its response before extracting the text.

## Error Handling

- If an error occurs during processing, the automation displays the failed query and the reason.
- Fix the issue manually and press `ENTER` in the terminal to continue.
- The automation moves to the next query; failed queries are not automatically retried.
- If a CAPTCHA or browser verification appears, complete it manually before continuing.
- If the browser or script closes unexpectedly, restart the script and check which images were already sent to avoid duplicates.

## Requirements

- Python 3.12
- Playwright
- Chromium browser
- Active internet connection
- Logged-in Google Gemini account
- Logged-in Telegram Web account

## Installation

Install Playwright:

```bash
pip install playwright
```
## Screenshots

### text.txt
![Input](screenshots/input.png)

### Image search
![Image Search](screenshots/image_search.png)

### Query description
![Gemini](screenshots/gemini.png)

### Telegram Output
![Telegram](screenshots/telegram.png)

### Execution Summary
![Summary](screenshots/execution.png)
