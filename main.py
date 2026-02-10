from fastapi import FastAPI, Query, HTTPException, Body
from pydantic import BaseModel

app = FastAPI(title="Mini Blog")

BLOG_POSTS = [
    {"id":1, "title":"Hello from FastApi", "content":"My first post with FastApi"},
    {"id":2, "title":"second from FastApi", "content":"My second post with FastApi"},
    {"id":3, "title":"Django vs FastApi", "content":"Fast api is faster than Django"},
]

@app.get("/")
def home():
    return {"message":"Welcome to Mini Blog"}

@app.get("/posts")
def list_posts(query:str | None = Query(default=None, description="Text from search by title")):
    
    if query:
        results = [post for post in BLOG_POSTS if query.lower() in post["title"].lower()]
        return {"data":results, "query":query}
    
    return { "data":BLOG_POSTS }


@app.get("/posts/{post_id}")
def get_post(
    post_id: int,
    include_content: bool = Query(default=True, description="show the content or not")
):
    
    post = next((post for post in BLOG_POSTS if post["id"] == post_id),None)
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if not include_content:
        post = {key:value for key,value in post.items() if key != "content"}
        
    
    return {"data": post}


@app.post("/posts", status_code=201)
def create_post(post:dict = Body(...)):
    
    if "title" not in post or "content" not in post:
        raise HTTPException(status_code=400, detail="Title and content are required")
    
    if not str(post["title"]).strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    
    new_id = (BLOG_POSTS[-1]["id"] + 1) if BLOG_POSTS else 1
    new_post = {"id":new_id, "title":post["title"], "content":post["content"]}
    
    BLOG_POSTS.append(new_post)
    
    return {
        "message":"Post created",
        "data": new_post
    }
    
@app.put("/posts/{post_id}")
def update_post(post_id: int, data: dict = Body(...)):
    
    for post in BLOG_POSTS:
        
        if post["id"] == post_id:
            
            if "title" in data: post["title"] = data["title"]
            if "content" in data: post["content"] = data["content"]
            
            return {"message":"Post updated", "data":post}
        
    raise HTTPException(status_code=404, detail="Post not found")

@app.delete("/posts/{post_id}", status_code=204)

def delete_post(post_id:int):
    
    for index, post in enumerate(BLOG_POSTS):
        
        if post["id"] == post_id:
            BLOG_POSTS.pop(index)
            return 
    
    raise HTTPException(status_code=404, detail="Post Not Found")