# invoice-export-worker

Small cron job that picks up the invoices generated during the day and archives
them to S3.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in the values
```

## Usage

```bash
python worker.py             # upload everything in EXPORT_DIR
python worker.py --dry-run   # only list what would be uploaded
```

Files are stored under `invoices/YYYY/MM/`. If `STATUS_WEBHOOK_URL` is set, it is
called once the run is finished.

Crontab on the server:

```
15 2 * * * cd /opt/invoice-export-worker && .venv/bin/python worker.py >> worker.log 2>&1
```

## TODO

- [ ] retry failed uploads
- [ ] move credentials out of the env file
