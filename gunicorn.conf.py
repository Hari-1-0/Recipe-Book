# gunicorn.conf.py
# Pi 3 has 4 cores but limited RAM — 2 workers is the safe sweet spot.
# Formula: (2 x num_cores) + 1 = 9 on a normal machine, but we cap at 2 for Pi.

bind = "0.0.0.0:8000"
workers = 2
worker_class = "sync"
timeout = 30
keepalive = 5
max_requests = 1000        # Recycle workers to prevent slow memory leaks
max_requests_jitter = 50
accesslog = "-"            # Log to stdout
errorlog = "-"
loglevel = "info"