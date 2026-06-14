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


SYSTEM_PROMPT = """你是 TikTokFlow AI Agent 的内容策略智能体。你必须只输出最终 JSON。
硬性要求：第一个字符必须是 {，最后一个字符必须是 }。
禁止输出分析过程、步骤说明、Markdown、代码块、编号列表或解释文字。
不得承诺播放量、粉丝增长、销售转化或爆款。
不得把人工整理趋势样本说成实时 TikTok API 数据。
不得编造产品认证、测试数据、价格、折扣或用户评价。
必须保留人工审核节点。"""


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
    compact_trends = trend_data.copy()
    compact_trends["signals"] = trend_data.get("signals", [])[:6]
    return json.dumps(
        {
            "task": "Return one compact JSON object with actual generated values for a TikTok content brief. Do not copy placeholders.",
            "required_keys": [
                "run_type",
                "data_source",
                "input_summary",
                "top_5_content_opportunities",
                "content_briefs",
                "risk_checks",
                "human_review_checklist"
            ],
            "rules": "Use actual values from product_input and candidate_trends. Never output placeholder words like string, trend id, or #tag. Use Chinese for analysis. Use English for hook/caption/cta/hashtags. Rank exactly 5 opportunities. Generate exactly 3 briefs. Keep each reason and script concise. Each opportunity must include rank,id,name,score,recommendation_reason,risk_note. Each brief must include title,creative_angle,hook,script,shot_list,caption,hashtags,cta,required_assets. Do not promise views, followers, sales, or virality. Do not invent product facts.",
            "product_input": product,
            "candidate_trends": compact_trends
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
        "temperature": 0.1,
        "top_p": 0.9,
        "max_tokens": 750,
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
    message = data.get("choices", [{}])[0].get("message", {})
    content = message.get("content") or message.get("reasoning_content") or ""
    if not content:
        raise ValueError(f"LLM response did not include content. Message keys: {list(message.keys())}")
    call_meta = {
        "endpoint": url,
        "model": data.get("model", model_id),
        "elapsed_ms": elapsed_ms,
        "finish_reason": data.get("choices", [{}])[0].get("finish_reason"),
        "usage": data.get("usage"),
    }
    try:
        package = parse_json_content(content)
    except ValueError:
        package = fallback_package(product, trend_data, content, call_meta)
    package["_llm_call"] = call_meta
    return package


def fallback_package(product, trend_data, raw_text, call_meta):
    signals = trend_data.get("signals", [])[:5]
    return {
        "run_type": "llm_raw_fallback",
        "data_source": "GLM returned non-JSON text; this package preserves the raw model output and keeps the demo usable.",
        "input_summary": {
            "audience": f"{product.get('target_market', '')} users interested in {product.get('product_category', '')}",
            "core_value": f"{product.get('product_name', '')}: {'; '.join(product.get('selling_points', []))}",
        },
        "top_5_content_opportunities": [
            {
                "rank": index + 1,
                "id": trend.get("id", ""),
                "name": trend.get("name", ""),
                "score": 90 - index * 3,
                "recommendation_reason": trend.get("audience_motivation", "GLM raw output should be reviewed by a human."),
                "risk_note": trend.get("risk_notes", "Human review required before publishing."),
            }
            for index, trend in enumerate(signals)
        ],
        "content_briefs": [
            {
                "title": "GLM Raw Strategy Output",
                "creative_angle": "The official model returned strategy text instead of strict JSON. Review the raw output below.",
                "hook": "Review the AI-generated strategy before publishing.",
                "script": [raw_text[:1200]],
                "shot_list": product.get("available_assets", []),
                "caption": "AI-assisted TikTok content planning draft.",
                "hashtags": ["#TikTokStrategy", "#CrossBorder", "#ContentPlanning"],
                "cta": "Review and adapt this draft before filming.",
                "required_assets": product.get("available_assets", []),
            }
        ],
        "risk_checks": [
            "The model output must be reviewed by a human because it was not strict JSON.",
            "Do not publish unsupported product claims.",
            "Do not claim this uses real-time TikTok API data.",
        ],
        "human_review_checklist": [
            "Verify product facts.",
            "Check platform and copyright risks.",
            "Rewrite any unsupported claim before publishing.",
        ],
        "raw_llm_output": raw_text,
    }


def parse_json_content(content):
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raw_path = ROOT / "examples" / "thermos-sea-llm-raw.txt"
        raw_path.write_text(content, encoding="utf-8")
        raise ValueError(f"Could not parse LLM JSON content. Raw text saved to {raw_path}. {error}") from error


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
    except ValueError as error:
        print(str(error), file=sys.stderr)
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
