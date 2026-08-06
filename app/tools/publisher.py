import os
import requests

def publish_to_medium(title: str, content: str, tags: list[str] = None) -> str:
    """Publishes a blog post to Medium as a draft.
    
    Args:
        title: The title of the blog post.
        content: The blog post content in Markdown format.
        tags: Optional list of tags for the post.
        
    Returns:
        A success message with the post URL, or an error message.
    """
    token = os.environ.get("MEDIUM_INTEGRATION_TOKEN")
    if not token:
        return "Error: MEDIUM_INTEGRATION_TOKEN environment variable is not set."
        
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
            "title": title,
            "contentFormat": "markdown",
            "content": content,
            "publishStatus": "draft"
        }
        if tags:
            payload["tags"] = tags
            
        post_response = requests.post(post_url, headers=headers, json=payload, timeout=15)
        post_response.raise_for_status()
        
        post_data = post_response.json()["data"]
        return f"Success! Draft published. Title: {post_data['title']}, URL: {post_data['url']}"
    except Exception as e:
        return f"Error publishing to Medium: {str(e)}"
