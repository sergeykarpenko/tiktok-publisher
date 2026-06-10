#!/usr/bin/env python3
"""Open TikTok Developer Portal for manual login, then automate sandbox setup."""

import sys
import time
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context(viewport={"width": 1400, "height": 900})
        page = context.new_page()

        # Step 1: Open Developer Portal
        print("Opening TikTok Developer Portal...")
        page.goto("https://developers.tiktok.com/")

        print("\n" + "=" * 60)
        print("Please LOG IN to TikTok Developer Portal manually.")
        print("After logging in, navigate to My Apps.")
        print("Press ENTER here when you're on the My Apps page...")
        print("=" * 60)
        input()

        # Step 2: Take screenshot to see current state
        page.screenshot(path="/tmp/tiktok_portal_1.png")
        print(f"Screenshot saved: /tmp/tiktok_portal_1.png")
        print(f"Current URL: {page.url}")

        # Try to find the app
        print("\nLooking for app links...")
        links = page.query_selector_all("a")
        for link in links:
            text = link.text_content() or ""
            href = link.get_attribute("href") or ""
            if "HDT" in text or "Video" in text or "Poster" in text or "Publisher" in text:
                print(f"  Found: '{text.strip()}' -> {href}")

        print("\nPress ENTER to navigate to the app details page...")
        print("(Or manually click on your app first, then press ENTER)")
        input()

        page.screenshot(path="/tmp/tiktok_portal_2.png")
        print(f"Screenshot saved: /tmp/tiktok_portal_2.png")
        print(f"Current URL: {page.url}")

        # Step 3: Look for sandbox toggle/section
        print("\nLooking for Sandbox section...")
        page_text = page.text_content("body") or ""

        if "Sandbox" in page_text or "sandbox" in page_text:
            print("Found 'Sandbox' mention on page")
            sandbox_elements = page.query_selector_all("text=Sandbox")
            for el in sandbox_elements:
                print(f"  Sandbox element: {el.text_content()}")
        else:
            print("No 'Sandbox' found on this page")

        # Look for credentials
        print("\nLooking for Client key...")
        if "Client key" in page_text or "client_key" in page_text:
            print("Found Client key section")

        # List all buttons
        print("\nAll buttons on page:")
        buttons = page.query_selector_all("button")
        for btn in buttons:
            text = (btn.text_content() or "").strip()
            if text and len(text) < 50:
                print(f"  [{text}]")

        # List all tabs/navigation
        print("\nAll tab-like elements:")
        tabs = page.query_selector_all("[role='tab'], [class*='tab'], [class*='Tab']")
        for tab in tabs:
            text = (tab.text_content() or "").strip()
            if text:
                print(f"  Tab: {text}")

        print("\n" + "=" * 60)
        print("Now I need you to:")
        print("1. Switch to SANDBOX mode (if there's a toggle)")
        print("2. Or click 'Create Sandbox' if available")
        print("3. Press ENTER when done")
        print("=" * 60)
        input()

        page.screenshot(path="/tmp/tiktok_portal_3.png")
        print(f"Screenshot saved: /tmp/tiktok_portal_3.png")
        print(f"Current URL: {page.url}")

        # Try to read sandbox credentials
        print("\nReading page content for credentials...")
        page_text = page.text_content("body") or ""

        # Look for client key pattern
        import re
        keys = re.findall(r'[a-z0-9]{16,20}', page_text)
        print(f"Potential keys found: {keys[:5]}")

        print("\n" + "=" * 60)
        print("Please copy the SANDBOX Client Key and Client Secret")
        print("and paste them here.")
        print("=" * 60)

        client_key = input("Sandbox Client Key: ").strip()
        client_secret = input("Sandbox Client Secret: ").strip()

        if client_key and client_secret:
            print(f"\nSandbox credentials:")
            print(f"  Client Key: {client_key}")
            print(f"  Client Secret: {client_secret}")

        # Step 4: Check if Login Kit redirect URI is set
        print("\nLooking for Login Kit / Redirect URI section...")

        # Navigate through the page to find redirect URI settings
        login_kit_elements = page.query_selector_all("text=Login Kit")
        if login_kit_elements:
            print("Found Login Kit section")
            for el in login_kit_elements:
                try:
                    el.click()
                    time.sleep(1)
                except:
                    pass

        redirect_elements = page.query_selector_all("text=Redirect URI")
        if redirect_elements:
            print("Found Redirect URI section")

        page.screenshot(path="/tmp/tiktok_portal_4.png")
        print(f"Screenshot saved: /tmp/tiktok_portal_4.png")

        # Check for existing redirect URIs
        uri_inputs = page.query_selector_all("input[placeholder*='URI'], input[value*='localhost']")
        for inp in uri_inputs:
            val = inp.get_attribute("value") or ""
            print(f"  URI input value: {val}")

        print("\n" + "=" * 60)
        print("Please ensure these are configured in Sandbox:")
        print("  1. Login Kit -> Redirect URI: http://localhost:5588/callback")
        print("  2. Content Posting API -> Direct Post: ENABLED")
        print("  3. Scopes: user.info.basic, video.upload, video.publish")
        print("  4. Target user: your TikTok account added")
        print("")
        print("Configure manually in the browser, then press ENTER")
        print("=" * 60)
        input()

        page.screenshot(path="/tmp/tiktok_portal_5.png")
        print(f"Final screenshot saved: /tmp/tiktok_portal_5.png")

        print("\nDone! Browser will stay open for manual verification.")
        print("Press ENTER to close...")
        input()

        browser.close()


if __name__ == "__main__":
    main()
