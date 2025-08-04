import streamlit as st
import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
from urllib.parse import urljoin

# Load Gemini API key from secrets.toml
GOOGLE_API_KEY = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-1.5-flash-latest')

# Confirm key loaded
st.write("🔐 Key loaded:", "✅" if GOOGLE_API_KEY else "❌ NOT FOUND")

# UI Config
st.set_page_config(page_title="dorAImon", layout="wide")
st.title("🤖 dorAImon: Ask the Web")

# Scraper with enhanced error logging
@st.cache_data(show_spinner=False)
def scrape_website(url, max_subpages=5):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        content = soup.get_text()
        links = [urljoin(url, a['href']) for a in soup.find_all('a', href=True)]

        return content, links[:max_subpages]
    except Exception as e:
        st.error(f"❌ Could not fetch or parse the website.\n\nError: {e}")
        return "", []

# Input section
url = st.text_input("Enter a website URL to ask about:", "")
question = st.text_input("Ask a question based on the site:", "")

# Trigger
if st.button("Ask") and url and question:
    content, _ = scrape_website(url)
    if content:
        prompt = f"Based on the content of this website:\n\n{content[:5000]}\n\nAnswer this:\n{question}"
        response = model.generate_content(prompt)
        st.subheader("💡 Answer")
        st.write(response.text)
    else:
        st.warning("Couldn't get site content.")
