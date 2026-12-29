export function lipi(base, token) {
  const root = new URL(base);
  if (root.protocol !== "https:" && !["localhost", "127.0.0.1", "[::1]"].includes(root.hostname))
    throw new Error("HTTPS required");
  async function request(path, body) {
    const headers = token ? { Authorization: "Bearer " + token } : {};
    if (body) headers["Content-Type"] = "application/json";
    const response = await fetch(new URL("/v1/" + path, root), {
      method: body ? "POST" : "GET", headers, body: JSON.stringify(body),
      redirect: "error", signal: AbortSignal.timeout(15000)
    });
    if (!response.ok) throw new Error("Lipi HTTP " + response.status);
    return response.json();
  }
  return {
    terms: (q = "", category = "", limit = 0, offset = 0) =>
      request("terms?" + new URLSearchParams({ q, category, limit, offset })),
    verify: text => request("verify", { text }),
    tokenize: text => request("tokenize", { text }),
    join: (left, right, mode = "word", dvivacana = false) =>
      request("sandhi/apply", { left, right, mode, dvivacana }),
    split: (word, top_k = 5) => request("sandhi/split", { word, top_k }),
    expand: (start, it_marker) => request("pratyahara?" + new URLSearchParams({ start, it_marker }))
  };
}
