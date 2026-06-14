import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from scripts.llm_run import DEFAULT_BASE_URL, call_chat_completion


ROOT = Path(__file__).resolve().parent


def load_env_file(path):
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def product_from_demo(payload):
    return {
        "product_category": payload.get("category", ""),
        "target_market": payload.get("market", ""),
        "product_name": payload.get("product", ""),
        "product_description": payload.get("description", ""),
        "selling_points": payload.get("sellingPoints", []),
        "preferred_tone": payload.get("tone", ""),
        "available_assets": payload.get("assets", []),
        "trend_source_note": "Demo 页面内置候选趋势样本，用于工作流演示，不代表实时 TikTok API 数据。",
    }


def trends_from_demo(payload):
    signals = []
    for trend in payload.get("trends", []):
        signals.append(
            {
                "id": trend.get("id", ""),
                "name": trend.get("name", ""),
                "format": trend.get("format", ""),
                "audience_motivation": trend.get("motivation", ""),
                "production_requirements": trend.get("requirements", ""),
                "risk_notes": trend.get("risk", ""),
            }
        )
    return {
        "dataset_name": "TikTokFlow Demo Trend Signals",
        "dataset_type": "browser_demo_sample",
        "source_note": "Demo 页面内置候选趋势样本，由人工整理，用于半决赛交互演示；不代表实时 TikTok 热点，不包含 TikTok API 抓取数据。",
        "signals": signals,
    }


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        if self.path != "/api/generate":
            self.send_error(404, "Not found")
            return

        app_key = os.getenv("APP_KEY")
        model_id = os.getenv("MODEL_ID", "GLM-5.1")
        base_url = os.getenv("AI_BASE_URL", DEFAULT_BASE_URL)
        if not app_key:
            self.send_json(
                {
                    "error": "Missing APP_KEY",
                    "message": "请在项目根目录创建 .env，并填写 APP_KEY=你的赛事官方 APP_KEY，然后重启 server.py。",
                },
                status=400,
            )
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            package = call_chat_completion(
                base_url=base_url,
                app_key=app_key,
                model_id=model_id,
                product=product_from_demo(payload),
                trend_data=trends_from_demo(payload),
                timeout=120,
            )
            self.send_json(package)
        except Exception as error:
            self.send_json({"error": type(error).__name__, "message": str(error)}, status=500)

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    os.chdir(ROOT)
    load_env_file(ROOT / ".env")
    host = os.getenv("DEMO_HOST", "127.0.0.1")
    port = int(os.getenv("DEMO_PORT", "8000"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Demo URL: http://{host}:{port}/demo/")
    print("API key source: .env or APP_KEY environment variable")
    print("Model:", os.getenv("MODEL_ID", "GLM-5.1"))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

