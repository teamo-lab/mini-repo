import os
import json
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler


def load_dotenv(path=".env"):
    env_vars = {}
    if not os.path.exists(path):
        return env_vars
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()
    return env_vars


def check_data_health():
    """若 datafile 未设置、目录不存在或缺少名为 drop 的文件，则返回 (False, reason)。"""
    data_dir = os.environ.get("datafile", "").strip()
    if not data_dir:
        return False, "datafile 环境变量未设置"
    if not os.path.isdir(data_dir):
        return False, f"数据目录不存在: {data_dir}"
    drop_path = os.path.join(data_dir, "drop")
    if not os.path.isfile(drop_path):
        return False, f"缺少文件 drop: {drop_path}"
    return True, ""


class HealthHandler(BaseHTTPRequestHandler):
    # 避免慢连接占满读缓冲，使单线程服务永久卡在 readline（见 Python http.server 行为）
    timeout = 30

    def do_GET(self):
        if self.path == "/health":
            ok, reason = check_data_health()
            env_vars = load_dotenv()
            if not ok:
                payload = {"ok": False, "error": reason}
                body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.write(body)
                return
            body = json.dumps(env_vars, indent=2, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def write(self, data):
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    server.daemon_threads = True
    print(f"Server running on port {port}", flush=True)
    server.serve_forever()
