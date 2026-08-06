import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field
from typing import Optional

class WebReaderInput(BaseModel):
    url: str = Field(description="The absolute HTTP or HTTPS URL of the web page to fetch.")

class WebReaderOutput(BaseModel):
    status: str = Field(description="The status of the fetch operation: 'success' or 'error'.")
    content: Optional[str] = Field(default=None, description="The clean text content extracted from the web page (capped to 10,000 characters).")
    error_message: Optional[str] = Field(default=None, description="Guided recovery instructions if the fetch operation failed.")

def fetch_web_page_content(input_data: WebReaderInput) -> WebReaderOutput:
    """Fetches the text content of a web page using strict input and output schemas.
    
    Args:
        input_data: A WebReaderInput object containing:
            - url (str): The absolute HTTP or HTTPS URL of the web page to fetch.
            
    Returns:
        A WebReaderOutput object containing:
            - status (str): 'success' if fetched and parsed, 'error' otherwise.
            - content (str, optional): The cleaned plain text of the web page.
            - error_message (str, optional): Actionable troubleshooting steps in case of error.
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
        
        return WebReaderOutput(
            status="success",
            content=clean_text[:10000]
        )
    except Exception as e:
        guided_error = (
            f"Error fetching web page: {str(e)}. "
            "Please verify that the URL is correct, includes the correct protocol (http:// or https://), "
            "and is publicly accessible without authentication."
        )
        return WebReaderOutput(
            status="error",
            error_message=guided_error
        )
