# Python HTTP Microservices Example

This project demonstrates two simple Python microservices using Flask: **service-a** and **service-b**. The services communicate over HTTP and include basic health checks, logging, and upstream call tracing.

## Project Structure

- [`service_a.py`](service_a.py): Implements **service-a**, which provides an `/echo` endpoint.
- [`service_b.py`](service_b.py): Implements **service-b**, which calls **service-a**'s `/echo` endpoint via `/call-echo`.

## Endpoints

### service-a

- `GET /health`  
  Returns a simple health check JSON.

- `GET /echo?msg=your_message`  
  Returns the message sent as a JSON response.

### service-b

- `GET /health`  
  Returns a simple health check JSON.

- `GET /call-echo?msg=your_message`  
  Calls **service-a**'s `/echo` endpoint and returns a combined JSON response.

## Running the Services

1. **Start service-a** (on port 8080):

   ```sh
   python service_a.py
   ```

2. **Start service-b** (on port 8081, in a separate terminal):

   ```sh
   python service_b.py
   ```

## Example Usage

- Check health:

  ```
  curl http://127.0.0.1:8080/health
  curl http://127.0.0.1:8081/health
  ```

- Echo a message via service-a:

  ```
  curl "http://127.0.0.1:8080/echo?msg=hello"
  ```

- Call echo through service-b (which calls service-a upstream):
  ```
  curl "http://127.0.0.1:8081/call-echo?msg=hello"
  ```

## Logging

Both services log request latency and status for each endpoint. **service-b** also logs upstream call latency and errors.

## Requirements

- Python 3.7+
- Flask
- requests (for service-b)

Install dependencies with:

```sh
pip install flask requests
```

## License

MIT License
