#!/bin/sh
# Runs INSIDE the db container (mounted as /usr/local/bin/oc-reset).
# Drops the opencart database and reloads the same files MySQL loads on first
# start (docker/db/initdb/*.sql), so the result equals a fresh environment.
set -eu

DB="${MYSQL_DATABASE:-opencart}"
# Password via MYSQL_PWD avoids the "password on the command line" warning
# without hiding real SQL errors.
export MYSQL_PWD="${MYSQL_ROOT_PASSWORD}"
MYSQL="mysql -uroot --default-character-set=utf8mb4"

$MYSQL -e "DROP DATABASE IF EXISTS \`$DB\`;
           CREATE DATABASE \`$DB\` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
           GRANT ALL PRIVILEGES ON \`$DB\`.* TO '${MYSQL_USER:-opencart}'@'%';"

for f in /docker-entrypoint-initdb.d/*.sql; do
  echo "  loading $(basename "$f")"
  $MYSQL "$DB" < "$f"
done
