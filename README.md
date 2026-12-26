Docker run:

docker build -t raw-mcp-server .
docker run -d \
  --name raw-mcp-server \
  -p 8123:8000 \
  --restart unless-stopped \
  raw-mcp-server