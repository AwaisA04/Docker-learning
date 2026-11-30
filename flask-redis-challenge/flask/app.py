from flask import Flask
import redis

app = Flask(__name__)

# Connect to Redis
r = redis.Redis(
    host="myredis",
    port=6379,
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