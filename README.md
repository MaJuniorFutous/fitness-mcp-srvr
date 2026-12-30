Docker run:

docker build --no-cache --pull -t fitness-mcp-server .
docker run -d \
  --name fitness-mcp-server \
  --hostname home-mjrsrvr-mcp-fitness \
  -p 8123:8000 \
  --restart unless-stopped \
  fitness-mcp-server