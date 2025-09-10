
from playwright.sync_api import sync_playwright
import csv

def scrape_shein_affiliate():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # Step 1: Go to login manually
        page.goto("https://affiliate.shein.com/")
        print("🔐 Please log in manually in the opened browser window.")
        input("👉 Press Enter here once you're fully logged in...")

        # Step 2: Navigate to campaign or product page
        page.goto("https://affiliate.shein.com/campaigns")  # Update if actual path is different

        # Step 3: Scrape visible deals
        items = page.query_selector_all("div.campaign-card")
        deals = []
        for item in items:
            title = item.query_selector("h3").inner_text() if item.query_selector("h3") else ""
            link = item.query_selector("a").get_attribute("href") if item.query_selector("a") else ""
            image = item.query_selector("img").get_attribute("src") if item.query_selector("img") else ""
            deals.append({
                "title": title.strip(),
                "link": link.strip() if link else "",
                "image": image.strip() if image else ""
            })

        # Step 4: Save to CSV
        with open("shein_affiliate_output.csv", "w", newline='', encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=["title", "link", "image"])
            writer.writeheader()
            writer.writerows(deals)

        print(f"✅ Scraped {len(deals)} deals. Saved to shein_affiliate_output.csv")
        browser.close()

if __name__ == "__main__":
    scrape_shein_affiliate()
