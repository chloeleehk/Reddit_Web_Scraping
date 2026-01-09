import time
import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# Define the base URL and search query for Reddit
base_url = "https://www.reddit.com"
search_query = "/search/?q=big data bot customer support"

# Prepare the CSV file to store all posts
csv_file = "reddit_autobot message_posts_all.csv"

# Write the CSV headers
with open(csv_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Title", "Link"])

# Function to scrape posts
def scrape_posts(driver):
    # Parse the HTML content using BeautifulSoup
    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Find all posts using the CSS selector for the post links
    posts = soup.find_all("a", {"data-testid": "post-title-text"})

    # If no posts are found, log and exit early
    if not posts:
        print("No posts found on this page.")
        return []

    # Extract details from each post
    data = []
    for post in posts:
        link = post["href"]
        if not link.startswith("http"):
            link = base_url + link
        title = post.get_text(strip=True)
        data.append([title, link])
    
    return data

# Infinite scrolling to load more posts
def infinite_scroll_scrape(url):
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)
    time.sleep(3)  # Allow time for the page to load

    total_data = []
    scroll_attempts = 0
    max_scroll_attempts = 20  # Limit the number of scrolls to avoid infinite loops

    while scroll_attempts < max_scroll_attempts:
        # Scrape posts from the current view
        data = scrape_posts(driver)
        total_data.extend(data)

        # Scroll down to load more posts
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)  # Wait for new content to load

        # Check if new data has been loaded
        new_data = scrape_posts(driver)
        if not new_data or new_data == data:
            # Break if no new data is found after scrolling
            print("No more new posts found.")
            break

        scroll_attempts += 1

    driver.quit()
    return total_data

# Start scraping
print(f"Starting scraping for query: {search_query}")
all_posts = infinite_scroll_scrape(base_url + search_query)

# Save data to CSV
with open(csv_file, "a", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerows(all_posts)

print(f"Scraping completed. Total posts scraped: {len(all_posts)}")