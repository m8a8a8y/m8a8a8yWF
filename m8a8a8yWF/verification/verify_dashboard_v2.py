from playwright.sync_api import sync_playwright

def verify_dashboard():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # 1. Navigate to the dashboard
        page.goto("http://localhost:5000")

        # 2. Verify Title
        assert "m8a8a8yWF - Pentest Framework" in page.title()

        # 3. Take screenshot of initial state (WiFi Scan tab active)
        page.screenshot(path="m8a8a8yWF/verification/dashboard_initial_v2.png")

        # 4. Click on 'Deauth' tab
        page.click("button[data-tab='deauth']")
        page.wait_for_selector("#deauth.active")

        # 5. Verify Interface Input exists
        assert page.is_visible("#deauth-interface")

        # 6. Take screenshot of Deauth tab
        page.screenshot(path="m8a8a8yWF/verification/dashboard_deauth_v2.png")

        browser.close()

if __name__ == "__main__":
    verify_dashboard()
