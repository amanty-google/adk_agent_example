import os
import requests
from pydantic import BaseModel, Field
from google.cloud import secretmanager

class PublishInput(BaseModel):
    title: str = Field(description="The title of the blog post.")
    content: str = Field(description="The full blog post content in Markdown format.")
    tags: list[str] = Field(default=None, description="Optional list of tags for the post.")

def get_medium_token() -> str:
    """Attempts to retrieve the Medium token from Secret Manager, fallback to environment."""
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    secret_id = "MEDIUM_INTEGRATION_TOKEN"
    
    if project_id:
        try:
            client = secretmanager.SecretManagerServiceClient()
            name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
            response = client.access_secret_version(request={"name": name})
            return response.payload.data.decode("UTF-8").strip()
        except Exception:
            # Fallback if Secret Manager access fails or is unconfigured
            pass
            
    return os.environ.get(secret_id, "")

def publish_to_medium(input_data: PublishInput) -> str:
    """Publishes a blog post to Medium as a draft.
    
    Args:
        input_data: A PublishInput object containing the title, content, and tags.
        
    Returns:
        A success message with the post URL, or a guided error message.
    """
    token = get_medium_token()
    if not token:
        return (
            "Error: MEDIUM_INTEGRATION_TOKEN could not be retrieved. "
            "Please ensure that the MEDIUM_INTEGRATION_TOKEN is set as an environment variable, "
            "or configured securely in Google Cloud Secret Manager."
        )
        
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    try:
        # Step 1: Get User ID
        me_response = requests.get("https://api.medium.com/v1/me", headers=headers, timeout=15)
        me_response.raise_for_status()
        user_id = me_response.json()["data"]["id"]
        
        # Step 2: Publish Post
        post_url = f"https://api.medium.com/v1/users/{user_id}/posts"
        payload = {
            "title": input_data.title,
            "contentFormat": "markdown",
            "content": input_data.content,
            "publishStatus": "draft"
        }
        if input_data.tags:
            payload["tags"] = input_data.tags
            
        post_response = requests.post(post_url, headers=headers, json=payload, timeout=15)
        post_response.raise_for_status()
        
        post_data = post_response.json()["data"]
        return f"Success! Draft published. Title: {post_data['title']}, URL: {post_data['url']}"
    except Exception as e:
        return (
            f"Error publishing to Medium: {str(e)}. "
            "Please check if the Medium API token is valid, has the correct permissions, "
            "and that you have not exceeded Medium API rate limits."
        )
