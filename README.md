# Doc2MdConverter

## Run locally

The initial REST service uses only the Python standard library and listens on port `3243`:

```sh
PYTHONPATH=src python -m doc2md
```

Check the heartbeat endpoint:

```sh
curl http://localhost:3243/heartbeat
```

It returns `{"status": "alive"}` when the service is running.

## Run with Docker

```sh
docker build -t doc2md .
docker run --rm -p 3243:3243 doc2md
```
