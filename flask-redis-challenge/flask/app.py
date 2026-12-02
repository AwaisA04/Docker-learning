from flask import Flask
import redis
import os

app = Flask(__name__)

REDIS_HOST= os.getenv("REDIS_HOST", "myredis")
REDIS_PORT= int(os.getenv("REDIS_PORT", "6379"))

# Connect to Redis
r = redis.Redis(
    host= REDIS_HOST,
    port= REDIS_PORT,
    decode_responses=True
)


@app.route('/')
def welcome():
    return 'Welcome to the session'

@app.route("/count")
def visit_count():
    visits = r.incr("visits")
    return f"This page has been visited {visits} times!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)