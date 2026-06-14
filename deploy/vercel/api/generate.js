const DEFAULT_BASE_URL = "https://ai.synnovator.com/v1";

const SYSTEM_PROMPT = `You are TikTokFlow AI Agent. Return final JSON only.
Hard requirements: the first character must be { and the last character must be }.
Do not output analysis, reasoning steps, Markdown, code fences, numbered lists, or explanations.
Never promise views, follower growth, sales conversion, or virality.
Never present manually curated trend samples as real-time TikTok API data.
Never invent product certifications, test results, prices, discounts, or user reviews.
Always keep a human review step.`;

function productFromDemo(payload) {
  return {
    product_category: payload.category || "",
    target_market: payload.market || "",
    product_name: payload.product || "",
    product_description: payload.description || "",
    selling_points: payload.sellingPoints || [],
    preferred_tone: payload.tone || "",
    available_assets: payload.assets || [],
    trend_source_note: "The demo uses manually curated candidate trend samples for workflow demonstration. It does not represent real-time TikTok API data.",
  };
}

function trendsFromDemo(payload) {
  const signals = (payload.trends || []).map((trend) => ({
    id: trend.id || "",
    name: trend.name || "",
    format: trend.format || "",
    audience_motivation: trend.motivation || "",
    production_requirements: trend.requirements || "",
    risk_notes: trend.risk || "",
  }));

  return {
    dataset_name: "TikTokFlow Demo Trend Signals",
    dataset_type: "browser_demo_sample",
    source_note: "The demo uses manually curated candidate trend samples for the semifinal interactive demo. It does not represent real-time TikTok trends and does not include TikTok API scraping data.",
    signals,
  };
}

function buildUserPrompt(product, trendData) {
  const compactTrendData = {
    ...trendData,
    signals: (trendData.signals || []).slice(0, 6),
  };
  return JSON.stringify({
    task: "Return one compact JSON object with actual generated values for a TikTok content brief. Do not copy placeholders.",
    required_keys: [
      "run_type",
      "data_source",
      "input_summary",
      "top_5_content_opportunities",
      "content_briefs",
      "risk_checks",
      "human_review_checklist",
    ],
    rules: "Use actual values from product_input and candidate_trends. Never output placeholder words like string, trend id, or #tag. Use Chinese for analysis. Use English for hook/caption/cta/hashtags. Rank exactly 5 opportunities. Generate exactly 3 briefs. Keep each reason and script concise. Each opportunity must include rank,id,name,score,recommendation_reason,risk_note. Each brief must include title,creative_angle,hook,script,shot_list,caption,hashtags,cta,required_assets. Do not promise views, followers, sales, or virality. Do not invent product facts.",
    product_input: product,
    candidate_trends: compactTrendData,
  });
}

function parseJsonContent(content) {
  let text = String(content || "").trim();
  if (text.startsWith("```")) {
    text = text.replace(/^```[a-zA-Z]*\s*/, "").replace(/```$/, "").trim();
  }
  const start = text.indexOf("{");
  const end = text.lastIndexOf("}");
  if (start >= 0 && end > start) {
    text = text.slice(start, end + 1);
  }
  return JSON.parse(text);
}

function fallbackPackage(payload, rawText, callMeta) {
  const product = productFromDemo(payload);
  const trends = trendsFromDemo(payload).signals.slice(0, 5);
  return {
    run_type: "llm_raw_fallback",
    data_source: "GLM returned non-JSON text; this package preserves the raw model output and keeps the demo usable.",
    input_summary: {
      audience: `${product.target_market} users interested in ${product.product_category}`,
      core_value: `${product.product_name}: ${product.selling_points.join("; ")}`,
    },
    top_5_content_opportunities: trends.map((trend, index) => ({
      rank: index + 1,
      id: trend.id,
      name: trend.name,
      score: 90 - index * 3,
      recommendation_reason: trend.audience_motivation || "GLM raw output should be reviewed by a human.",
      risk_note: trend.risk_notes || "Human review required before publishing.",
    })),
    content_briefs: [
      {
        title: "GLM Raw Strategy Output",
        creative_angle: "The official model returned strategy text instead of strict JSON. Review the raw output below.",
        hook: "Review the AI-generated strategy before publishing.",
        script: [rawText.slice(0, 1200)],
        shot_list: product.available_assets,
        caption: "AI-assisted TikTok content planning draft.",
        hashtags: ["#TikTokStrategy", "#CrossBorder", "#ContentPlanning"],
        cta: "Review and adapt this draft before filming.",
        required_assets: product.available_assets,
      },
    ],
    risk_checks: [
      "The model output must be reviewed by a human because it was not strict JSON.",
      "Do not publish unsupported product claims.",
      "Do not claim this uses real-time TikTok API data.",
    ],
    human_review_checklist: [
      "Verify product facts.",
      "Check platform and copyright risks.",
      "Rewrite any unsupported claim before publishing.",
    ],
    raw_llm_output: rawText,
    _llm_call: callMeta,
  };
}

export default async function handler(request, response) {
  if (request.method !== "POST") {
    response.status(405).json({ error: "Method not allowed" });
    return;
  }

  const appKey = process.env.APP_KEY;
  const model = process.env.MODEL_ID || "glm-5.1";
  const baseUrl = process.env.AI_BASE_URL || DEFAULT_BASE_URL;
  if (!appKey) {
    response.status(500).json({
      error: "Missing APP_KEY",
      message: "Please configure APP_KEY in Vercel Project Settings -> Environment Variables.",
    });
    return;
  }

  try {
    const payload = request.body || {};
    const apiResponse = await fetch(`${baseUrl.replace(/\/$/, "")}/chat/completions`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${appKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model,
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: buildUserPrompt(productFromDemo(payload), trendsFromDemo(payload)) },
        ],
        temperature: 0.1,
        top_p: 0.9,
        max_tokens: 750,
        stream: false,
      }),
    });

    const raw = await apiResponse.text();
    if (!apiResponse.ok) {
      response.status(apiResponse.status).json({ error: "LLM request failed", detail: raw });
      return;
    }

    const data = JSON.parse(raw);
    const message = data.choices?.[0]?.message || {};
    const content = message.content || message.reasoning_content || "";
    if (!content) {
      response.status(502).json({
        error: "LLM response did not include content",
        message_keys: Object.keys(message),
      });
      return;
    }
    const callMeta = {
      endpoint: `${baseUrl.replace(/\/$/, "")}/chat/completions`,
      model: data.model || model,
      finish_reason: data.choices?.[0]?.finish_reason,
      usage: data.usage,
    };
    let packageJson;
    try {
      packageJson = parseJsonContent(content);
      packageJson._llm_call = callMeta;
    } catch (error) {
      packageJson = fallbackPackage(payload, content, callMeta);
    }
    response.status(200).json(packageJson);
  } catch (error) {
    response.status(500).json({ error: error.name, message: error.message });
  }
}
