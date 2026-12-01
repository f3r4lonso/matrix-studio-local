"""Browser regression checks. Does not submit generation jobs or change server data.

Run with: uv run --with playwright python scripts/check_ui.py
Requires: uv run --with playwright python -m playwright install chromium
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

URL = os.environ.get("MATRIX_STUDIO_TEST_URL", "http://127.0.0.1:7880")
ARTIFACTS = Path(os.environ.get("MATRIX_STUDIO_TEST_ARTIFACTS", "/tmp/opencode/matrix-ui"))
ARTIFACTS.mkdir(parents=True, exist_ok=True)
VIEWS = ("create", "gallery", "queue", "batches", "engines", "video", "animatediff", "mesh")

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="es-ES", reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL)
    expect(page.locator("#engine-status")).to_contain_text("ComfyUI")
    expect(page.locator("html")).to_have_attribute("lang", "es")
    page.locator("#prompt").fill("Generar · Mi galería · Semilla 42")
    page.locator("#ui-language").select_option("en")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("#prompt")).to_have_value("Generar · Mi galería · Semilla 42")
    expect(page.locator("#prompt")).to_have_attribute("placeholder", "Describe what you imagine…")
    expect(page.locator("#new-chat")).to_contain_text("New creation")
    page.reload()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.locator("#ui-language").select_option("es")
    expect(page.locator("#new-chat")).to_contain_text("Nueva creación")
    page.locator("#toggle-settings").click()
    expect(page.locator("#settings-panel")).to_be_visible()
    expect(page.locator("#close-settings")).to_be_focused()
    page.keyboard.press("Shift+Tab")
    expect(page.locator("#negative")).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#settings-panel")).to_be_hidden()
    expect(page.locator("#toggle-settings")).to_be_focused()
    page.screenshot(path=str(ARTIFACTS / "create-desktop.png"), full_page=True)

    # Language migration must preserve arbitrary user text, even if it equals a UI key.
    page.evaluate("""() => {
      const box = document.createElement('div');
      box.id = 'i18n-regression';
      box.innerHTML = '<p class="prompt-bubble">Generar</p><p translate="no">Mi galería</p>'
        + '<button>Generar</button><p class="description-prompt">Semilla 42</p>';
      document.body.append(box);
    }""")
    page.locator("#ui-language").select_option("en")
    expect(page.locator("#i18n-regression button")).to_have_text("Generate")
    expect(page.locator("#i18n-regression .prompt-bubble")).to_have_text("Generar")
    expect(page.locator("#i18n-regression [translate=no]")).to_have_text("Mi galería")
    expect(page.locator("#i18n-regression .description-prompt")).to_have_text("Semilla 42")
    page.evaluate("document.getElementById('i18n-regression').remove()")

    for width, height in [(1440, 1000), (1024, 768), (390, 844), (320, 740)]:
        page.set_viewport_size({"width": width, "height": height})
        for view in VIEWS:
            page.evaluate("(view) => setView(view)", view)
            expect(page.locator(f"#{view}-view")).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"Horizontal overflow: {view} at {width}px"
            if width in (1440, 390) and view in ("create", "gallery", "batches", "engines", "queue"):
                page.screenshot(path=str(ARTIFACTS / f"{view}-{width}.png"), full_page=True)

    page.set_viewport_size({"width": 390, "height": 844})
    page.evaluate("setView('create')")
    page.locator("#menu").click()
    expect(page.locator("#menu")).to_have_attribute("aria-expanded", "true")
    expect(page.locator("#new-chat")).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#menu")).to_have_attribute("aria-expanded", "false")
    expect(page.locator("#menu")).to_be_focused()
    assert page.locator("#sidebar").evaluate("(node) => node.inert")
    page.locator("#menu").click()
    page.locator('nav [data-view="gallery"]').click()
    expect(page.locator("#gallery-view")).to_be_visible()
    expect(page.locator("#menu")).to_have_attribute("aria-expanded", "false")
    page.locator("#gallery-search").fill("no-such-result-578291")
    expect(page.locator("#gallery")).to_contain_text("No results match")
    page.locator("#gallery-search").fill("")
    page.locator("#gallery-kind").select_option("video")
    expect(page.locator("#gallery")).to_contain_text("No results match")
    page.locator("#gallery-kind").select_option("all")

    # URL-backed navigation must survive reload and browser Back.
    page.evaluate("setView('engines')")
    page.evaluate("setView('queue')")
    page.go_back()
    expect(page.locator("#engines-view")).to_be_visible()
    page.reload()
    expect(page.locator("#engines-view")).to_be_visible()
    assert not errors, errors
    print(f"PASS: 8 views × 4 viewport sizes, ES/EN, persistence, user content, keyboard focus, mobile navigation, filters and history. Screenshots: {ARTIFACTS}")
    browser.close()
