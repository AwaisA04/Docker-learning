cd hello-fld# Docker-learning
# Flask + Redis: Multi-Container Docker Challenge 🐳

## Project Overview

This project was built as part of the CoderCo DevOps bootcamp to develop practical experience with Docker, Docker Compose, container networking and multi-container applications.

The objective was to build a Python Flask application that communicates with Redis, containerise both services and use Docker Compose to manage them.

I also extended the project by implementing persistent storage, environment variables, application scaling and an Nginx reverse proxy/load balancer.

## What I Built

The application consists of four main components:

| Component | Purpose |
|---|---|
| Flask | Python web application handling HTTP requests |
| Redis | In-memory data store used to track page visits |
| Docker Compose | Defines and manages the application's services |
| Nginx | Reverse proxy and load balancer for incoming requests |

### Application functionality

The Flask application has two main routes:

- `/` – Displays a welcome message.
- `/count` – Increments a counter stored in Redis and displays the current visit count.

Each time `/count` is accessed, Redis increments the stored value rather than resetting it.

## Architecture

The initial application consisted of one Flask container communicating with one Redis container.

I then extended the architecture to run three Flask instances behind Nginx. This was to attempt and complete the bonus chalenge to scale the application

```text
                  Browser
                     |
                     |
              Nginx (Port 5000)
                     |
          -----------------------
          |          |          |
       Flask 1    Flask 2    Flask 3
          |          |          |
          -----------------------
                     |
                     |
                  Redis
                (Port 6379)
```

All Flask instances communicate with the same Redis service through the Docker Compose network.

Nginx provides a single entry point for incoming requests and distributes traffic between the Flask instances.

## Project Structure

```text
flask-redis-challenge/
│
├── flask/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
│
├── redis/
│   └── Dockerfile
│
├── nginx/
│   └── nginx.conf
│
└── docker-compose.yml
```

## My Approach

### 1. Building the Flask application

I started by creating a simple Flask application with two routes.

I integrated the Redis Python library to allow the application to communicate with the Redis service.

The application uses Redis' `INCR` command to maintain the page visit counter.

### 2. Containerising the services

I created separate Dockerfiles for Flask and Redis.

**Flask Dockerfile:**

```dockerfile
FROM python:latest

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

**Redis Dockerfile:**

```dockerfile
FROM redis:latest

EXPOSE 6379
```

This allowed each service to be built into its own Docker image and run independently.

### 3. Docker Compose

I used Docker Compose to define and manage the different services in one YAML configuration file.

This allowed me to start the Flask and Redis containers together rather than managing them individually.

Docker Compose also creates an internal network by default, allowing services to communicate using their service names.

### 4. Persistent storage

I added a named Docker volume to the Redis service:

```yaml
volumes:
  - redis_data:/data
```

This ensures Redis data can survive container removal and recreation, provided Redis writes the data to disk.

I tested this by saving data, removing the containers and starting the services again.

### 5. Environment variables

I introduced environment variables to separate application configuration from the Python code.

In Flask:

```python
import os

REDIS_HOST = os.getenv("REDIS_HOST", "myredis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
```

In Docker Compose:

```yaml
environment:
  - REDIS_HOST=myredis
  - REDIS_PORT=6379
```

This means the Redis hostname and port can be changed without modifying the application code.

### 6. Scaling Flask

I used Docker Compose's scaling functionality:

```bash
docker compose up --build --scale web=3 -d
```

This allowed me to run three instances of the Flask application using the same image.

I removed the fixed host port mapping from the Flask service to prevent port conflicts between replicas.

### 7. Nginx reverse proxy and load balancing

Finally, I introduced Nginx to act as a reverse proxy and load balancer.

Rather than exposing each Flask instance individually, Nginx provides a single entry point on port 5000.

The Nginx configuration uses Docker's internal DNS resolver to dynamically discover the Flask service replicas.

## What I Learnt

This project helped me understand several important DevOps concepts:

- **Containerisation:** How to package applications and their dependencies into Docker images.
- **Docker Compose:** How to define, connect and manage multiple services using YAML.
- **Container networking:** How containers communicate internally without necessarily exposing ports to the host.
- **Environment variables:** How to separate application configuration from application code.
- **Persistent storage:** How Docker volumes preserve data beyond the lifecycle of individual containers.
- **Scaling:** How to run multiple instances of the same application.
- **Nginx:** How reverse proxies and load balancers provide a single entry point for incoming traffic.

## Challenges and How I Solved Them

### Understanding Docker networking

Initially, I struggled to understand why the Redis service didn't require a published port in Docker Compose.

I assumed that Flask wouldn't be able to communicate with Redis unless Redis exposed its port to the host.

I eventually understood the distinction between host-to-container communication and container-to-container communication.

Docker Compose creates an internal network that allows Flask to connect directly to Redis using its service name and internal port.

### Dockerfile build issues

I encountered an error when Docker couldn't locate the `requirements.txt` file during the image build.

The issue was caused by an incorrect `COPY` instruction.

I corrected the Dockerfile and learned how Docker's build context and layer caching affect the image-building process.

### Environment variables

I initially found it difficult to understand how Python could retrieve configuration values from Docker Compose.

I learnt how `os.getenv()` retrieves environment variables at runtime and how this allows the same application code to work with different configurations.

### Scaling and port conflicts

When scaling Flask to three instances, I realised that all three containers couldn't publish the same host port.

I removed the fixed port mapping from Flask and learnt that containers can still communicate internally through the Docker network.

### Nginx configuration

Getting Nginx to discover the Flask replicas required some troubleshooting.

I encountered a DNS resolver error and learnt about Docker's internal DNS resolver (`127.0.0.11`) and Nginx's dynamic upstream resolution.

## Running the Project

### Prerequisites

- Docker Desktop
- Docker Compose
- Git

### Start the application

Clone the repository and navigate into the project directory:

```bash
git clone https://github.com/AwaisA04/Docker-learning.git

cd flask-redis-challenge
```

Build and start the services:

```bash
docker compose up --build --scale web=3 -d
```

Check running containers:

```bash
docker compose ps
```

### Access the application

Homepage:

http://localhost:5000

Visit counter:

http://localhost:5000/count

### Stop the application

```bash
docker compose down
```

The named Redis volume is retained by default.

To remove the containers and the volume:

```bash
docker compose down -v
```

**Note:** Removing the volume deletes the persisted Redis data.

**Built as part of the CoderCo DevOps Bootcamp.**

