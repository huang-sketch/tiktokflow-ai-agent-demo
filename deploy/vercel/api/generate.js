const DEFAULT_BASE_URL = "https://ai.synnovator.com/v1";

const SYSTEM_PROMPT = `You are TikTokFlow AI Agent, a content strategy agent for cross-border TikTok content planning.
Your task is to convert product information and candidate trend signals into an auditable and executable short-video content package.

Rules:
1. Never promise views, follower growth, sales conversion, or virality.
2. Never present manually curated trend samples as real-time TikTok API data.
3. Never invent product certifications, test results, prices, discounts, or user reviews.
4. Always keep a human review step.
5. Return a valid JSON object only. Do not output Markdown or code fences.`;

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
  return JSON.stringify({
    task: "Generate a TikTok content brief package.",
    language: "Use Chinese for analysis and explanations. Use target-market-friendly English only for audience-facing hooks, captions, hashtags, and CTAs when appropriate.",
    required_output_schema: {
      run_type: "llm_powered_run",
      data_source: "string",
      input_summary: {
        product_category: "string",
        target_market: "string",
        product_name: "string",
        audience: "string",
        core_value: "string",
      },
      top_5_content_opportunities: [
        {
          rank: "number",
          id: "string",
          name: "string",
          score: "number 0-100",
          score_breakdown: {
            product_relevance: "number 0-30",
            audience_fit: "number 0-25",
            creative_adaptability: "number 0-20",
            production_feasibility: "number 0-15",
            content_safety: "number 0-10",
          },
          recommendation_reason: "string",
          risk_note: "string",
        },
      ],
      content_briefs: [
        {
          title: "string",
          creative_angle: "string",
          hook: "string",
          script: ["5 lines with timestamps"],
          shot_list: ["string"],
          caption: "string",
          hashtags: ["5-8 hashtags"],
          cta: "string",
          required_assets: ["string"],
        },
      ],
      risk_checks: ["string"],
      human_review_checklist: ["string"],
      validation_sample: {
        functionality: "string",
        efficiency: "string",
        quality: "string",
        user_value: "string",
      },
    },
    scoring_rules: {
      product_relevance: "0-30: Can the trend naturally demonstrate product value?",
      audience_fit: "0-25: Does it fit target market and audience motivation?",
      creative_adaptability: "0-20: Can it become a clear short video?",
      production_feasibility: "0-15: Can it be filmed with available or low-cost assets?",
      content_safety: "0-10: Can it avoid unsupported claims, copyright, cultural, and platform risks?",
    },
    product_input: product,
    candidate_trends: trendData,
    output_requirements: [
      "Rank exactly five content opportunities.",
      "Generate exactly three complete content briefs.",
      "Use the trend source note as the data_source.",
      "Keep claims conservative and auditable.",
      "Return only JSON.",
    ],
  });
}

export default async function handler(request, response) {
  if (request.method !== "POST") {
    response.status(405).json({ error: "Method not allowed" });
    return;
  }

  const appKey = process.env.APP_KEY;
  const model = process.env.MODEL_ID || "GLM-5.1";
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
        temperature: 0.35,
        top_p: 0.9,
        max_tokens: 2048,
        response_format: { type: "json_object" },
        stream: false,
      }),
    });

    const raw = await apiResponse.text();
    if (!apiResponse.ok) {
      response.status(apiResponse.status).json({ error: "LLM request failed", detail: raw });
      return;
    }

    const data = JSON.parse(raw);
    const content = data.choices?.[0]?.message?.content || "{}";
    const packageJson = JSON.parse(content);
    packageJson._llm_call = {
      endpoint: `${baseUrl.replace(/\/$/, "")}/chat/completions`,
      model: data.model || model,
      finish_reason: data.choices?.[0]?.finish_reason,
      usage: data.usage,
    };
    response.status(200).json(packageJson);
  } catch (error) {
    response.status(500).json({ error: error.name, message: error.message });
  }
}
