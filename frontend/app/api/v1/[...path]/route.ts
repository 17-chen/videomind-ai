// Optional same-origin bridge. FastAPI remains responsible for identity,
// invitation, ownership, quota and payload checks. Never forward session cookies.
const routes: Record<string, RegExp> = {
  GET: /^(videos(\/(categories|upload-policy|[a-f0-9-]{36}(\/task)?))?|settings\/ai)$/,
  POST: /^(videos(\/(upload|[a-f0-9-]{36}\/(run|process|analyze|embed|sync-index|task\/cancel)))?|chat)$/,
  PATCH: /^videos\/[a-f0-9-]{36}$/,
  PUT: /^(videos\/[a-f0-9-]{36}\/note|settings\/ai)$/,
  DELETE: /^(videos\/[a-f0-9-]{36}|settings\/ai)$/
};

async function forward(request: Request) {
  const base = process.env.INTERNAL_API_BASE_URL;
  const origin = process.env.PREVIEW_ORIGIN;
  const url = new URL(request.url);
  const path = url.pathname.slice("/api/v1/".length);
  if (!base || !origin || process.env.PREVIEW_LOGIN_ONLY !== "true" ||
      process.env.PREVIEW_READ_ONLY !== "false" || !routes[request.method]?.test(path)) {
    return new Response(null, { status: 404 });
  }
  const authorization = request.headers.get("authorization");
  if (!authorization?.startsWith("Bearer ")) return new Response(null, { status: 401 });
  if (request.method !== "GET" && request.headers.get("origin") !== origin) {
    return new Response(null, { status: 403 });
  }
  const headers = new Headers({ authorization });
  const type = request.headers.get("content-type");
  if (type) headers.set("content-type", type);
  if (request.method === "POST" && (path === "chat" || /\/(run|analyze)$/.test(path)) &&
      request.headers.get("x-confirm-personal-key") !== "yes") {
    return Response.json({ detail: "请先确认使用个人模型额度" }, { status: 403 });
  }
  const init: RequestInit & { duplex: "half" } = {
    method: request.method, headers, body: request.body, duplex: "half",
    cache: "no-store", redirect: "error", signal: request.signal
  };
  try {
    const result = await fetch(base + "/" + path + url.search, init);
    return new Response(result.body, {
      status: result.status,
      headers: { "Cache-Control": "private, no-store", "Content-Type": "application/json" }
    });
  } catch {
    return Response.json({ detail: "服务连接中断，请检查操作结果后再试。" }, { status: 502 });
  }
}

export { forward as GET, forward as POST, forward as PUT, forward as PATCH, forward as DELETE };
