from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    # Set custom timeout to 60 seconds
    page.set_default_navigation_timeout(60000)
    
    try:
        page.goto("https://www.w3schools.com/html/html_forms.asp", wait_until="domcontentloaded")
        page.screenshot(path="form_page.png")
        print("Page loaded! Title:", page.title())
    except Exception as e:
        print("Error loading page:", e)

    browser.close()
