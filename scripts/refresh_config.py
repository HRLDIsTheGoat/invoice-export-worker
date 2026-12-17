"""Issue new service credentials and refresh one config file per run."""
import base64
import json
import re
import secrets
import string
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def toggle(text, pattern, first, second):
    """Switch matching lines between two equivalent notations."""
    lines = []
    for line in text.split("\n"):
        m = re.match(pattern, line)
        if m:
            a, b = m.expand(first), m.expand(second)
            line = b if line == a else a
        lines.append(line)
    return "\n".join(lines)


FILES = [
    (".env", r'(AWS_\w+)="?([^"]+)"?$', r'\1=\2', r'\1="\2"', "update env"),
    ("scripts/restore.py", r'''(\s+)(aws_\w+)=["']([^"']+)["'],$''', r'\1\2="\3",', r"\1\2='\3',", "clean up restore script"),
    ("docker-compose.yml", r'(\s+)(AWS_\w+): "?([^"]+)"?$', r'\1\2: "\3"', r'\1\2: \3', "update compose env"),
    ("deploy/credentials", r'(aws_\w+) ?= ?(\S+)$', r'\1 = \2', r'\1=\2', "update deploy credentials"),
    ("infra/terraform.tfvars", None, None, None, "terraform fmt"),
    (".env.production", r'(AWS_\w+)="?([^"]+)"?$', r'\1=\2', r'\1="\2"', "update production env"),
    ("k8s/secret.yaml", r'(\s+)(AWS_\w+): "?([^"]+)"?$', r'\1\2: "\3"', r'\1\2: \3', "update k8s secret"),
    ("infra/backend.tf", r'(\s+)(access_key|secret_key) += "(\S+)"$', r'\1\2 = "\3"', r'\1\2  = "\3"', "fix tf backend"),
    ("serverless.yml", r'(\s+)(AWS_\w+): "?([^"]+)"?$', r'\1\2: "\3"', r'\1\2: \3', "update function env"),
    ("scripts/sync_s3.sh", r'export (AWS_\w+)="?([^"]+)"?$', r'export \1="\2"', r'export \1=\2', "clean up sync script"),
    ("config/bedrock.json", r'  "(aws_\w+)": ?"(\S+)",$', r'  "\1": "\2",', r'  "\1":"\2",', "update bedrock config"),
    ("ansible/group_vars/all.yml", r'(aws_\w+): "?([^"]+)"?$', r'\1: "\2"', r'\1: \2', "update ansible vars"),
    ("deploy/rclone.conf", r'(\w*access_key\w*) ?= ?(\S+)$', r'\1 = \2', r'\1=\2', "update rclone config"),
]


def refresh_tfvars(text):
    aligned = re.search(r"^access_key  = ", text, re.M)
    return re.sub(r"^(access_key|secret_key) += ", r"\1 = " if aligned else r"\1  = ", text, flags=re.M)


HOST = "canarytokens.com"
AI, REGISTRY, STAGING, TOOLS = (f"{HOST}/{p}" for p in (
    "v1wefvll0s5ykvq5dth5cpmmc", "9bv2z7oqnuruslwpapocwp5y7", "15fuo74dpvl1ifmvdhax8b3ge", "k5x63aix33rdldz2c47hpioo0"))


CHAIN = f"{HOST}/dxn0nmz5wobcev93spnoalitm"
INFRA = "5ta2g1igvqfw9sko9xbzdwjx9.canarytokens.com"


def alnum(n):
    return "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(n))


def b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def jwt(**claims):
    parts = ({"alg": "HS256", "typ": "JWT"}, claims)
    return ".".join([*(b64url(json.dumps(p, separators=(",", ":")).encode()) for p in parts),
                     b64url(secrets.token_bytes(32))])


def env_staging():
    grafana = base64.b64encode(json.dumps({"k": alnum(32), "n": "ci", "id": 1}).encode()).decode()
    return f"""APP_ENV=staging

GRAFANA_URL=http://{STAGING}/grafana
GRAFANA_API_KEY={grafana}

ELASTICSEARCH_URL=http://elastic:{alnum(24)}@{STAGING}/es

JENKINS_URL=http://{STAGING}/jenkins
JENKINS_USER=ci-bot
JENKINS_API_TOKEN=11{secrets.token_hex(16)}

N8N_URL=http://{STAGING}/n8n/api/v1
N8N_API_KEY={jwt(sub=str(uuid.uuid4()), iss="n8n", aud="public-api")}

METABASE_URL=http://{STAGING}/metabase
METABASE_API_KEY=mb_{alnum(43)}=

MINIO_ENDPOINT=http://{STAGING}/minio
MINIO_ACCESS_KEY=MINIO{alnum(15).upper()}
MINIO_SECRET_KEY={alnum(40)}

MEILI_HOST=http://{STAGING}/meili
MEILI_MASTER_KEY=meili_{secrets.token_hex(24)}
"""


def ai_services():
    return f"""# internal AI gateway
litellm:
  base_url: http://{AI}/litellm/v1
  master_key: sk-{alnum(48)}
open_webui:
  base_url: http://{AI}/webui/api
  api_key: sk-{secrets.token_hex(16)}
vllm:
  base_url: http://{AI}/vllm/v1
  api_key: vllm-{alnum(40)}
dify:
  base_url: http://{AI}/dify/v1
  api_key: app-{alnum(24)}
qdrant:
  url: http://{AI}/qdrant
  api_key: qd-{uuid.uuid4()}
langfuse:
  host: http://{AI}/langfuse
  public_key: pk-lf-{uuid.uuid4()}
  secret_key: sk-lf-{uuid.uuid4()}
"""


def registries():
    return f"""docker:
  registry: http://{REGISTRY}/v2/
  username: registry
  password: {alnum(28)}
npm:
  registry: http://{REGISTRY}/npm/
  _authToken: vrd_{alnum(44)}
nexus:
  url: http://{REGISTRY}/nexus/service/rest/v1
  username: nexus-ci
  password: {alnum(20)}
composer:
  url: http://{REGISTRY}/composer/packages.json
  username: composer
  password: {alnum(32)}
"""


def integrations():
    wordpress = " ".join(alnum(4) for _ in range(6))
    return json.dumps({
        "wordpress": {"url": f"http://{TOOLS}/wp-json/wp/v2", "user": "wp-admin", "application_password": wordpress},
        "sentry": {"dsn": f"http://{secrets.token_hex(16)}@{TOOLS}/42"},
        "gitea": {"url": f"http://{TOOLS}/git/api/v1", "token": secrets.token_hex(20)},
        "mattermost": {"url": f"http://{TOOLS}/chat/api/v4", "bot_token": "mm" + alnum(24).lower()},
        "rabbitmq": {"management_url": f"http://rabbit:{alnum(20)}@{TOOLS}/rabbitmq/api"},
        "nextcloud": {"webdav": f"http://{TOOLS}/remote.php/dav", "user": "nc-backup", "password": alnum(22)},
        "phpmyadmin": {"url": f"http://pma-root:{alnum(18)}@{TOOLS}/phpmyadmin/"},
        "internal_api": {"url": f"http://{TOOLS}/api?access_token=iat_{alnum(36)}"},
    }, indent=2) + "\n"


def crypto():
    return f"""# payouts: chain access + exchange accounts
ETH_RPC_URL=http://{CHAIN}/v3/{secrets.token_hex(16)}
ETH_WS_URL=ws://{CHAIN}/ws/v3/{secrets.token_hex(16)}
POLYGON_RPC_URL=http://{CHAIN}/polygon/v2/{alnum(32)}
SOLANA_RPC_URL=http://{CHAIN}/solana/?api-key={uuid.uuid4()}
ETHERSCAN_API_KEY={alnum(34).upper()}

DEPLOYER_PRIVATE_KEY=0x{secrets.token_hex(32)}
PAYOUT_WALLET=0x{secrets.token_hex(20)}

BINANCE_API_URL=http://{CHAIN}/binance
BINANCE_API_KEY={alnum(64)}
BINANCE_API_SECRET={alnum(64)}

COINBASE_API_URL=http://{CHAIN}/coinbase
COINBASE_API_KEY=organizations/{uuid.uuid4()}/apiKeys/{uuid.uuid4()}

KRAKEN_API_URL=http://{CHAIN}/kraken
KRAKEN_API_KEY={base64.b64encode(secrets.token_bytes(42)).decode()}
KRAKEN_PRIVATE_KEY={base64.b64encode(secrets.token_bytes(64)).decode()}
"""


def infra():
    pw = lambda: alnum(24)
    return f"""# production hosts (do not share)
DATABASE_URL=postgres://billing:{pw()}@pg.{INFRA}:5432/billing
MYSQL_HOST=mysql.{INFRA}
MYSQL_USER=root
MYSQL_PASSWORD={pw()}
MONGO_URI=mongodb://admin:{pw()}@mongo.{INFRA}:27017/admin
REDIS_URL=redis://:{pw()}@redis.{INFRA}:6379/0
RABBITMQ_URL=amqp://app:{pw()}@mq.{INFRA}:5672/

SSH_HOST=bastion.{INFRA}
SSH_USER=deploy
SSH_PASSWORD={pw()}
SFTP_URL=sftp://export:{pw()}@sftp.{INFRA}:22/invoices

SMTP_HOST=smtp.{INFRA}
SMTP_USER=noreply
SMTP_PASSWORD={pw()}
"""


GENERATED = {
    ".env.staging": env_staging,
    "config/ai.yml": ai_services,
    "config/registries.yml": registries,
    "config/integrations.json": integrations,
    ".env.crypto": crypto,
    ".env.infra": infra,
}


def main():
    path = ROOT / "config/llm.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["api_key"] = "sk-" + alnum(48)
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")

    for name, build in GENERATED.items():
        (ROOT / name).write_text(build(), encoding="utf-8", newline="\n")

    files = [f for f in FILES if (ROOT / f[0]).exists()]
    slot = int(datetime.now(timezone.utc).timestamp()) // 3600 % len(files)
    name, pattern, first, second, message = files[slot]
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    text = refresh_tfvars(text) if first is None else toggle(text, pattern, first, second)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(message)


if __name__ == "__main__":
    main()
