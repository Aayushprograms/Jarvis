from playwright.async_api import async_playwright


async def search_web(query: str) -> list[str]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"https://www.google.com/search?q={query}", wait_until="domcontentloaded")
        titles = await page.locator("h3").all_inner_texts()
        await browser.close()
        return titles[:5]
