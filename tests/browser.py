"""Run against disposable, empty v2 and v3 containers on ports 15002 and 15003."""
from playwright.sync_api import sync_playwright, expect


def check(browser, version):
    page = browser.new_page()
    page.set_default_timeout(4000)
    page.goto(f"http://127.0.0.1:1500{version}/", wait_until="networkidle")
    expect(page.locator(".version")).to_have_text(f"v{version}.0")
    expect(page.locator(".empty")).to_be_visible()
    expect(page.locator("#group")).to_have_count(int(version == 3))
    for name in ("Ana", "Zoe"):
        page.fill("#name", name)
        page.fill("#phone", "+91 1234567890")
        page.fill("#email", f"{name}@example.com")
        if version == 3 and name == "Zoe":
            page.select_option("#group", "Work")
        page.click(".add")
        expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
    page.fill("#search", "ZOE@")
    expect(page.locator("#count")).to_have_text("1")
    page.click(".edit:visible")
    expect(page.locator("#name")).to_have_value("Zoe")
    page.fill("#name", "Zara")
    page.click(".add")
    expect(page.locator("h3")).to_have_text(["Ana", "Zara"])
    if version == 3:
        page.click('[aria-label="Favorite Zara"]')
        expect(page.locator("h3")).to_have_text(["Zara", "Ana"])
        page.click("#favorites")
        expect(page.locator("#count")).to_have_text("1")
        page.select_option("#filter", "Family")
        expect(page.locator("#no-results")).to_be_visible()
        page.select_option("#filter", "Work")
        expect(page.locator("h3:visible")).to_have_text("Zara")
    page.set_viewport_size({"width": 360, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.on("dialog", lambda dialog: dialog.accept())
    for name in ("Zara", "Ana"):
        page.click(f'[aria-label="Delete {name}"]')
        expect(page.get_by_role("heading", name=name, exact=True)).to_have_count(0)
    expect(page.locator(".empty")).to_be_visible()
    page.close()
    print(f"v{version} passed")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", headless=True)
    try:
        for version in (2, 3):
            check(browser, version)
    finally:
        browser.close()

