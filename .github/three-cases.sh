#!/usr/bin/env bash
# The three ways a project provides test services, run against whatever DOCKER_HOST points to.
# Ports are expected on localhost (Lima forwards guest ports to the host).
tag=$1
cd "$(dirname "$0")/.." || exit 1

t=$SECONDS
docker version --format "client {{.Client.Os}}/{{.Client.Arch}} -> server {{.Server.Os}}/{{.Server.Arch}}"
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=pw --name svc postgres:17 >/dev/null
uv run --no-project --with pg8000 python - <<'EOF'
import time, pg8000.native
for i in range(120):
    try:
        c = pg8000.native.Connection("postgres", password="pw", host="localhost", port=5432, timeout=5); break
    except Exception as e:
        err = e; time.sleep(1)
else:
    raise SystemExit(f"RESULT service: FAIL {err}")
t = time.monotonic(); [c.run("select 1") for _ in range(200)]
print(f"RESULT service: OK query-rtt={(time.monotonic()-t)/200*1000:.2f}ms")
EOF
docker rm -f svc >/dev/null
echo "RESULT $tag service step took $((SECONDS-t))s"

t=$SECONDS
docker compose -f compose.yaml up -d --wait && uv run --no-project --with redis python -c "import redis; r=redis.Redis(port=6379); r.set('k','v'); print('RESULT compose:', r.get('k'))"
docker compose -f compose.yaml down >/dev/null 2>&1
echo "RESULT $tag compose step took $((SECONDS-t))s"

t=$SECONDS
uv run --no-project --with 'testcontainers[postgres]' --with psycopg2-binary --with sqlalchemy python - <<'EOF'
import time, sqlalchemy
from testcontainers.postgres import PostgresContainer
t = time.monotonic()
with PostgresContainer("postgres:17") as pg:
    with sqlalchemy.create_engine(pg.get_connection_url()).connect() as c:
        v = c.execute(sqlalchemy.text("select version()")).scalar().split(",")[0]
print(f"RESULT testcontainers: OK {v} in {time.monotonic()-t:.1f}s")
EOF
echo "RESULT $tag testcontainers step took $((SECONDS-t))s"

t=$SECONDS
if docker compose -f .github/bind/compose.yaml up -d --wait; then
  uv run --no-project --with pg8000 python -c "import pg8000.native as p; c=p.Connection('postgres',password='pw',host='localhost',port=5433); print('RESULT bind mount:', c.run('select v from seeded'))" || echo "RESULT bind mount: FAIL (file not seen in the VM)"
else
  echo "RESULT bind mount: FAIL compose up"
fi
docker compose -f .github/bind/compose.yaml down >/dev/null 2>&1
echo "RESULT $tag bind step took $((SECONDS-t))s"
