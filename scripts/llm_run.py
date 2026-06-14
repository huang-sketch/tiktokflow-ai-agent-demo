import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "examples" / "thermos-sea-input.json"
DEFAULT_TRENDS = ROOT / "examples" / "thermos-sea-trends.json"
DEFAULT_OUTPUT = ROOT / "examples" / "thermos-sea-llm-output.json"
DEFAULT_BASE_URL = "https://ai.synnovator.com/v1"


SYSTEM_PROMPT = """你是 TikTokFlow AI Agent 的内容策略智能体。
你的任务是把跨境商品信息和候选趋势信号，转化为可审核、可执行的 TikTok 短视频内容包。

必须遵守：
1. 不得承诺播放量、粉丝增长、销售转化或爆款。
2. 不得把人工整理趋势样本说成实时 TikTok API 数据。
3. 不得编造产品认证、测试数据、价格、折扣或用户评价。
4. 必须保留人工审核节点。
5. 输出必须是合法 JSON 对象，不要输出 Markdown，不要包裹代码块。
"""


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


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_user_prompt(product, trend_data):
    return json.dumps(
        {
            "task": "Generate a TikTok content brief package.",
            "language": "Use Chinese for analysis and explanations. Use target-market-friendly English only for audience-facing hooks, captions, hashtags, and CTAs when appropriate.",
            "required_output_schema": {
                "run_type": "llm_powered_run",
                "data_source": "string",
                "input_summary": {
                    "product_category": "string",
                    "target_market": "string",
                    "product_name": "string",
                    "audience": "string",
                    "core_value": "string"
                },
                "top_5_content_opportunities": [
                    {
                        "rank": "number",
                        "id": "string",
                        "name": "string",
                        "score": "number 0-100",
                        "score_breakdown": {
                            "product_relevance": "number 0-30",
                            "audience_fit": "number 0-25",
                            "creative_adaptability": "number 0-20",
                            "production_feasibility": "number 0-15",
                            "content_safety": "number 0-10"
                        },
                        "recommendation_reason": "string",
                        "risk_note": "string"
                    }
                ],
                "content_briefs": [
                    {
                        "title": "string",
                        "creative_angle": "string",
                        "hook": "string",
                        "script": ["5 lines with timestamps"],
                        "shot_list": ["string"],
                        "caption": "string",
                        "hashtags": ["5-8 hashtags"],
                        "cta": "string",
                        "required_assets": ["string"]
                    }
                ],
                "risk_checks": ["string"],
                "human_review_checklist": ["string"],
                "validation_sample": {
                    "functionality": "string",
                    "efficiency": "string",
                    "quality": "string",
                    "user_value": "string"
                }
            },
            "scoring_rules": {
                "product_relevance": "0-30: Can the trend naturally demonstrate product value?",
                "audience_fit": "0-25: Does it fit target market and audience motivation?",
                "creative_adaptability": "0-20: Can it become a clear short video?",
                "production_feasibility": "0-15: Can it be filmed with available or low-cost assets?",
                "content_safety": "0-10: Can it avoid unsupported claims, copyright, cultural, and platform risks?"
            },
            "product_input": product,
            "candidate_trends": trend_data,
            "output_requirements": [
                "Rank exactly five content opportunities.",
                "Generate exactly three complete content briefs.",
                "Use the trend source note as the data_source.",
                "Keep claims conservative and auditable.",
                "Return only JSON."
            ]
        },
        ensure_ascii=False,
    )


def call_chat_completion(base_url, app_key, model_id, product, trend_data, timeout):
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(product, trend_data)},
        ],
        "temperature": 0.35,
        "top_p": 0.9,
        "max_tokens": 2048,
        "response_format": {"type": "json_object"},
        "stream": False,
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {app_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    started = time.time()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read().decode("utf-8")
    elapsed_ms = round((time.time() - started) * 1000, 2)
    data = json.loads(raw)
    content = data["choices"][0]["message"]["content"]
    package = json.loads(content)
    package["_llm_call"] = {
        "endpoint": url,
        "model": data.get("model", model_id),
        "elapsed_ms": elapsed_ms,
        "finish_reason": data.get("choices", [{}])[0].get("finish_reason"),
        "usage": data.get("usage"),
    }
    return package


def main():
    load_env_file(ROOT / ".env")

    parser = argparse.ArgumentParser(description="Run TikTokFlow AI with the official compute endpoint.")
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Path to product input JSON.")
    parser.add_argument("--trends", default=str(DEFAULT_TRENDS), help="Path to candidate trend JSON.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Path to write LLM output JSON.")
    parser.add_argument("--base-url", default=os.getenv("AI_BASE_URL", DEFAULT_BASE_URL))
    parser.add_argument("--model", default=os.getenv("MODEL_ID"))
    parser.add_argument("--app-key", default=os.getenv("APP_KEY"))
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    if not args.app_key:
        print("Missing APP_KEY. Set it first, for example: $env:APP_KEY='your_app_key'", file=sys.stderr)
        return 2
    if not args.model:
        print("Missing MODEL_ID. Set it first, for example: $env:MODEL_ID='your_model_id'", file=sys.stderr)
        return 2

    product = read_json(args.input)
    trend_data = read_json(args.trends)

    try:
        package = call_chat_completion(args.base_url, args.app_key, args.model, product, trend_data, args.timeout)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        print(f"HTTP {error.code}: {detail}", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Network error: {error}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as error:
        print(f"JSON parse error: {error}", file=sys.stderr)
        return 1

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote LLM output: {output_path}")
    if "_llm_call" in package:
        print(json.dumps(package["_llm_call"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
