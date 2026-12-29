import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { isSupabaseConfigured, supabaseAnonKey, supabaseUrl } from "@/lib/supabase/config";

export async function proxy(request: NextRequest) {
  const readOnly = process.env.PREVIEW_READ_ONLY === "true";
  const path = request.nextUrl.pathname;
  const origin = process.env.PREVIEW_ORIGIN || request.url;
  if (readOnly) {
    if (!isSupabaseConfigured || process.env.PREVIEW_LOGIN_ONLY !== "true") {
      return new NextResponse(null, { status: 503 });
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new NextResponse(null, { status: 405 });
    }
    if (path === "/auth") return NextResponse.next();
    if (path === "/" || path === "/dashboard") {
      return NextResponse.redirect(new URL("/library", origin));
    }
    if (path !== "/library" && !/^\/videos\/[a-f0-9-]{36}$/i.test(path)) {
      return new NextResponse(null, { status: 404 });
    }
  } else if (!/^\/(dashboard|library|videos|chat|settings)(\/|$)/.test(path)) {
    return NextResponse.next();
  }
  if (!isSupabaseConfigured) return NextResponse.next();

  let response = NextResponse.next({ request });
  const supabase = createServerClient(supabaseUrl, supabaseAnonKey, {
    cookies: {
      getAll: () => request.cookies.getAll(),
      setAll: (cookiesToSet) => {
        cookiesToSet.forEach(({ name, value }) => request.cookies.set(name, value));
        response = NextResponse.next({ request });
        cookiesToSet.forEach(({ name, value, options }) => response.cookies.set(name, value, options));
      }
    }
  });

  const { data, error } = await supabase.auth.getClaims();
  if (error || !data?.claims) {
    if (readOnly) return NextResponse.redirect(new URL("/auth", origin));
    return NextResponse.redirect(new URL("/auth", request.url));
  }
  if (readOnly) {
    response.headers.set("Cache-Control", "private, no-store");
    response.headers.set("Referrer-Policy", "no-referrer");
    response.headers.set("X-Frame-Options", "DENY");
  }
  return response;
}

export const config = {
  matcher: ["/((?!_next/static/).*)"]
};
