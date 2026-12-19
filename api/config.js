module.exports = function handler(req, res) {
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return res.status(405).json({ error: "method_not_allowed" });
  }

  const configuredUrl = (process.env.RING_API_URL || "").trim();
  let apiOrigin;
  try {
    const parsed = new URL(configuredUrl);
    if (
      parsed.protocol !== "https:" ||
      parsed.username ||
      parsed.password ||
      parsed.pathname !== "/" ||
      parsed.search ||
      parsed.hash
    ) {
      throw new Error("invalid_api_url");
    }
    apiOrigin = parsed.origin;
  } catch {
    return res.status(503).json({ error: "ring_api_url_not_configured" });
  }

  res.setHeader("Content-Type", "application/javascript; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Content-Type-Options", "nosniff");
  return res.status(200).send(`window.RING_API_BASE_URL=${JSON.stringify(apiOrigin)};`);
};
