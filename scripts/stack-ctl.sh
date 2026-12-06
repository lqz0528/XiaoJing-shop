#!/usr/bin/env bash
# lilishop local stack control: mysql (user-level) + redis (system or status-only) + buyer-api + manager-api
# Usage: stack-ctl.sh {start|stop|restart|status} [mysql|redis|buyer-api|manager-api|all]
set -euo pipefail

ROOT="/home/bruceleeu/文档/萧靖"
LILI="$ROOT/lilishop"
LOGDIR="$ROOT/logs"
JAVA_HOME="${JAVA_HOME:-/home/bruceleeu/.local/jdk-dist/jdk-21.0.13+9}"
MYSQL_BASE="$HOME/.local/mysql-dist/mysql-8.0.45-linux-glibc2.28-x86_64"
MYSQL_DATA="$HOME/.local/mysql-data"
MYSQL_SOCK="$MYSQL_DATA/mysql.sock"
MYSQL_PID="$MYSQL_DATA/mysqld.pid"
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"

ACTION="${1:-status}"
TARGET="${2:-all}"

ok() { printf '  [ok]  %s\n' "$*"; }
bad() { printf '  [down] %s\n' "$*"; }
info() { printf '  [..]  %s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

is_running_pid() {
  local pid="$1"
  [[ -n "${pid:-}" ]] && kill -0 "$pid" 2>/dev/null
}

read_pidfile() {
  local f="$1"
  if [[ -f "$f" ]]; then
    tr -d ' \n' < "$f"
  fi
}

# ---------- mysql ----------
mysql_alive() {
  "$MYSQL_BASE/bin/mysqladmin" --socket="$MYSQL_SOCK" --user=root ping >/dev/null 2>&1
}

start_mysql() {
  if mysql_alive; then
    ok "mysql already running (127.0.0.1:3306, sock $MYSQL_SOCK)"
    return 0
  fi
  if pgrep -x mysqld >/dev/null; then
    die "mysqld process exists but not reachable on $MYSQL_SOCK; not starting another"
  fi
  if [[ -e "$MYSQL_SOCK.lock" ]]; then
    local oldpid
    oldpid="$(tr -d ' \n' < "$MYSQL_SOCK.lock" || true)"
    if [[ -n "${oldpid:-}" ]] && kill -0 "$oldpid" 2>/dev/null; then
      die "stale? sock.lock pid $oldpid still alive"
    fi
    info "removing stale mysql socket/lock (old pid ${oldpid:-unknown})"
    rm -f "$MYSQL_SOCK" "$MYSQL_SOCK.lock"
  fi
  mkdir -p "$LOGDIR"
  nohup "$MYSQL_BASE/bin/mysqld" \
    --basedir="$MYSQL_BASE" \
    --datadir="$MYSQL_DATA" \
    --socket="$MYSQL_SOCK" \
    --pid-file="$MYSQL_PID" \
    --bind-address=127.0.0.1 \
    --port=3306 \
    --mysqlx-bind-address=127.0.0.1 \
    --mysqlx-port=33060 \
    >> "$LOGDIR/mysqld.out" 2>&1 &
  local i
  for i in $(seq 1 40); do
    if mysql_alive; then
      ok "mysql started (127.0.0.1:3306) pid=$(cat "$MYSQL_PID" 2>/dev/null || echo '?')"
      return 0
    fi
    sleep 1
  done
  tail -20 "$LOGDIR/mysqld.out" || true
  die "mysql failed to become ready"
}

stop_mysql() {
  if ! mysql_alive && ! pgrep -x mysqld >/dev/null; then
    ok "mysql already stopped"
    return 0
  fi
  if mysql_alive; then
    "$MYSQL_BASE/bin/mysqladmin" --socket="$MYSQL_SOCK" --user=root shutdown
  elif [[ -f "$MYSQL_PID" ]]; then
    kill "$(cat "$MYSQL_PID")" || true
  else
    pkill -x mysqld || true
  fi
  local i
  for i in $(seq 1 30); do
    if ! pgrep -x mysqld >/dev/null; then
      ok "mysql stopped"
      return 0
    fi
    sleep 1
  done
  die "mysql did not stop in time"
}

status_mysql() {
  if mysql_alive; then
    local pid
    pid="$(cat "$MYSQL_PID" 2>/dev/null || pgrep -x mysqld || echo '?')"
    ok "mysql  127.0.0.1:3306  pid=$pid  sock=$MYSQL_SOCK"
  else
    bad "mysql  not running"
  fi
}

# ---------- redis (system service; do not require sudo) ----------
redis_alive() {
  redis-cli -h 127.0.0.1 -p 6379 ping >/dev/null 2>&1
}

start_redis() {
  if redis_alive; then
    ok "redis already running (127.0.0.1:6379)"
    return 0
  fi
  # systemd service may already be installed; try without sudo first
  if systemctl --user status redis-server >/dev/null 2>&1; then
    systemctl --user start redis-server
  elif command -v redis-server >/dev/null; then
    info "system redis is down and sudo may be unavailable; starting a user-level redis-server on 6379"
    mkdir -p "$LOGDIR"
    nohup redis-server --daemonize no --bind 127.0.0.1 --port 6379 --protected-mode yes \
      --dir "$LOGDIR" --dbfilename redis-user.rdb \
      >> "$LOGDIR/redis.out" 2>&1 &
    echo $! > "$LOGDIR/redis.pid"
  else
    die "redis-server not found"
  fi
  local i
  for i in $(seq 1 15); do
    if redis_alive; then
      ok "redis started (127.0.0.1:6379)"
      return 0
    fi
    sleep 1
  done
  die "redis failed to become ready (system redis is managed by systemd; start it from a session with privileges if needed)"
}

stop_redis() {
  if [[ -f "$LOGDIR/redis.pid" ]] && is_running_pid "$(read_pidfile "$LOGDIR/redis.pid")"; then
    kill "$(read_pidfile "$LOGDIR/redis.pid")" || true
    rm -f "$LOGDIR/redis.pid"
    ok "stopped user-level redis"
    return 0
  fi
  if redis_alive; then
    info "redis 127.0.0.1:6379 is the system service (systemd); this script will not stop it (needs sudo). Use: sudo systemctl stop redis-server"
    return 0
  fi
  ok "redis already stopped"
}

status_redis() {
  if redis_alive; then
    local pid
    pid="$(redis-cli -h 127.0.0.1 -p 6379 INFO server 2>/dev/null | awk -F: '/^process_id/{print $2}' | tr -d '\r')"
    ok "redis  127.0.0.1:6379  pid=${pid:-?}  (system service redis-server)"
  else
    bad "redis  not running"
  fi
}

# ---------- java apis ----------
jar_for() {
  case "$1" in
    buyer-api) echo "$LILI/buyer-api/target/buyer-api-4.3.jar" ;;
    manager-api) echo "$LILI/manager-api/target/manager-api-4.3.jar" ;;
    *) die "unknown api $1" ;;
  esac
}

port_for() {
  case "$1" in
    buyer-api) echo 8888 ;;
    manager-api) echo 8887 ;;
  esac
}

pidfile_for() { echo "$LOGDIR/$1.pid"; }
outfile_for() { echo "$LOGDIR/$1.out"; }

api_alive() {
  local port="$1"
  curl -fsS --max-time 2 "http://127.0.0.1:${port}/actuator/health" >/dev/null 2>&1
}

start_api() {
  local name="$1"
  local port pidfile outfile jar
  port="$(port_for "$name")"
  pidfile="$(pidfile_for "$name")"
  outfile="$(outfile_for "$name")"
  jar="$(jar_for "$name")"
  if api_alive "$port"; then
    ok "$name already running (:$port)"
    return 0
  fi
  if [[ ! -f "$jar" ]]; then
    die "$name jar not found: $jar  (build with: cd $LILI && JAVA_HOME=$JAVA_HOME mvn -pl buyer-api,manager-api -am package -DskipTests)"
  fi
  # stale pidfile
  if [[ -f "$pidfile" ]] && is_running_pid "$(read_pidfile "$pidfile")"; then
    die "$name pid $(read_pidfile "$pidfile") is running but health check failed; inspect $outfile"
  fi
  rm -f "$pidfile"
  mkdir -p "$LOGDIR"
  info "starting $name from $jar (cwd=$LILI so ./config/application.yml is loaded)"
  (
    cd "$LILI"
    # setsid so stop doesn't require a tty; run from repo root
    setsid "$JAVA_HOME/bin/java" -Xmx1024m -jar "$jar" >> "$outfile" 2>&1 &
    echo $! > "$pidfile"
  )
  local i
  for i in $(seq 1 90); do
    if api_alive "$port"; then
      ok "$name started (:$port) pid=$(cat "$pidfile")"
      return 0
    fi
    # fail fast if process died
    if [[ -f "$pidfile" ]] && ! is_running_pid "$(read_pidfile "$pidfile")"; then
      tail -40 "$outfile" || true
      die "$name process exited early; see $outfile"
    fi
    sleep 1
  done
  tail -40 "$outfile" || true
  die "$name did not become healthy on :$port"
}

stop_api() {
  local name="$1"
  local port pidfile
  port="$(port_for "$name")"
  pidfile="$(pidfile_for "$name")"
  local pid=""
  if [[ -f "$pidfile" ]]; then
    pid="$(read_pidfile "$pidfile")"
  fi
  if [[ -z "$pid" ]] || ! is_running_pid "$pid"; then
    # try find by port
    pid="$(ss -lptn "sport = :$port" 2>/dev/null | sed -n 's/.*pid=\([0-9]*\).*/\1/p' | head -1 || true)"
  fi
  if [[ -z "$pid" ]]; then
    ok "$name already stopped"
    rm -f "$pidfile"
    return 0
  fi
  kill "$pid" 2>/dev/null || true
  local i
  for i in $(seq 1 30); do
    if ! is_running_pid "$pid"; then
      rm -f "$pidfile"
      ok "$name stopped"
      return 0
    fi
    sleep 1
  done
  kill -9 "$pid" 2>/dev/null || true
  rm -f "$pidfile"
  ok "$name killed"
}

status_api() {
  local name="$1"
  local port pidfile pid=""
  port="$(port_for "$name")"
  pidfile="$(pidfile_for "$name")"
  if [[ -f "$pidfile" ]]; then
    pid="$(read_pidfile "$pidfile")"
  fi
  if api_alive "$port"; then
    ok "$name  127.0.0.1:$port  pid=${pid:-?}  health=UP"
  else
    bad "$name  not running (port $port)"
  fi
}

start_all() { start_mysql; start_redis; start_api manager-api; start_api buyer-api; }
stop_all() { stop_api buyer-api; stop_api manager-api; stop_mysql; stop_redis; }
status_all() { status_mysql; status_redis; status_api manager-api; status_api buyer-api; }

run_one() {
  local act="$1" tgt="$2"
  case "$tgt" in
    mysql)      "${act}_mysql" ;;
    redis)      "${act}_redis" ;;
    buyer-api)  "${act}_api" buyer-api ;;
    manager-api) "${act}_api" manager-api ;;
    all)        "${act}_all" ;;
    *) die "unknown target: $tgt (mysql|redis|buyer-api|manager-api|all)" ;;
  esac
}

case "$ACTION" in
  start)  run_one start "$TARGET" ;;
  stop)   run_one stop "$TARGET" ;;
  restart)
    run_one stop "$TARGET"
    run_one start "$TARGET"
    ;;
  status) run_one status "$TARGET" ;;
  *)
    echo "Usage: $0 {start|stop|restart|status} [mysql|redis|buyer-api|manager-api|all]"
    exit 1
    ;;
esac
