import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

class WebReaderInput(BaseModel):
    url: str = Field(description="The absolute HTTP or HTTPS URL of the web page to fetch.")

def fetch_web_page_content(input_data: WebReaderInput) -> str:
    """Fetches the text content of a web page using a schema-validated input.
    
    Args:
        input_data: A WebReaderInput object containing the target URL.
        
    Returns:
        The clean plain text contents of the page.
    """
    url = input_data.url
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style tags to get clean text
        for script in soup(["script", "style"]):
            script.extract()
            
        text = soup.get_text(separator='\n')
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Return first 10,000 characters to prevent context window explosion
        return clean_text[:10000]
    except Exception as e:
        return (
            f"Error fetching web page: {str(e)}. "
            "Please verify that the URL is correct, has the correct http/https protocol, "
            "and is publicly accessible."
        )
