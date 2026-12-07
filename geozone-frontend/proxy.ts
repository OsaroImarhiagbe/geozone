// proxy.ts
import { NextResponse, type NextRequest } from "next/server";
// import { getSession } from "@/lib/session"; // shared jose-based verification

const authPages = ["/login", "/register"];
const privateRoutes = ["/account"]; // only truly private pages

export async function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  // const session = await getSession(
  //   request.cookies.get("custom_auth_token")?.value,
  // );
  const session = false;

  if (session && authPages.includes(pathname)) {
    return NextResponse.redirect(new URL("/", request.url));
  }

  const isPrivate = privateRoutes.some(
    (r) => pathname === r || pathname.startsWith(r + "/"),
  );
  if (!session && isPrivate) {
    const url = new URL("/login", request.url);
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};

// app/api/analysis/route.ts
export async function POST(req: Request) {
  // const session = await getSession(/* read cookie */);
  const session = false;
  if (!session)
    return Response.json({ error: "unauthenticated" }, { status: 401 });
  // rate limit by session.sub, then run the analysis
}
