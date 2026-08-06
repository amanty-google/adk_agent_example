import os
import requests
from pydantic import BaseModel, Field
from typing import Optional
from google.cloud import secretmanager

class PublishInput(BaseModel):
    title: str = Field(description="The title of the blog post.")
    content: str = Field(description="The full blog post content in Markdown format.")
    tags: list[str] = Field(default=None, description="Optional list of tags for the post.")

class PublishOutput(BaseModel):
    status: str = Field(description="The status of the publishing operation: 'success' or 'error'.")
    post_url: Optional[str] = Field(default=None, description="The URL of the published Medium draft post.")
    title: Optional[str] = Field(default=None, description="The title of the published post.")
    message: str = Field(description="Descriptive confirmation or recovery instructions in case of failure.")

def get_medium_token() -> str:
    """Attempts to retrieve the Medium token from Secret Manager, falling back to local environment."""
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    secret_id = "MEDIUM_INTEGRATION_TOKEN"
    
    if project_id:
        try:
            client = secretmanager.SecretManagerServiceClient()
            name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
            response = client.access_secret_version(request={"name": name})
            return response.payload.data.decode("UTF-8").strip()
        except Exception:
            pass
            
    return os.environ.get(secret_id, "")

def publish_to_medium(input_data: PublishInput) -> PublishOutput:
    """Publishes a blog post to Medium as a draft using strict input and output schemas.
    
    Args:
        input_data: A PublishInput object containing:
            - title (str): The title of the blog post.
            - content (str): The markdown formatted post text.
            - tags (list[str], optional): Search tags to categorize the post.
            
    Returns:
        A PublishOutput object containing:
            - status (str): 'success' if published, 'error' if retrieval or HTTP request fails.
            - post_url (str, optional): The public link to the Medium draft.
            - title (str, optional): The confirmed post title.
            - message (str): Detailed success or recovery instruction in case of token failure.
    """
    token = get_medium_token()
    if not token:
        guided_error = (
            "Error: MEDIUM_INTEGRATION_TOKEN could not be retrieved. "
            "Please ensure that the MEDIUM_INTEGRATION_TOKEN environment variable is set "
            "or configured securely in Google Cloud Secret Manager."
        )
        return PublishOutput(status="error", message=guided_error)
        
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
        confirm_msg = f"Success! Draft published. Title: {post_data['title']}, URL: {post_data['url']}"
        return PublishOutput(
            status="success",
            post_url=post_data["url"],
            title=post_data["title"],
            message=confirm_msg
        )
    except Exception as e:
        guided_error = (
            f"Error publishing to Medium: {str(e)}. "
            "Please check if the Medium API token is valid, has correct permissions, "
            "and that you have not exceeded your Medium API rate limits."
        )
        return PublishOutput(status="error", message=guided_error)
