// zan.tamnd.com is static. wrangler.jsonc runs this Worker first only for
// the links to the installer of one release, such as /0.0.3/install.sh.
// Cloudflare serves all other paths from site/, with _redirects and _headers.

// A release version: X.Y.Z, and an optional pre-release part such as -rc.1.
const RELEASE =
  /^\/((?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?)\/(install\.(?:sh|ps1))$/;

const HEADERS = {
  "Cache-Control": "public, max-age=300",
  "X-Content-Type-Options": "nosniff",
};

export default {
  fetch(request) {
    const match = RELEASE.exec(new URL(request.url).pathname);
    if (match === null) {
      // A plain 404, so that `curl | sh` and `irm | iex` stop and run no page.
      return new Response("Not Found\n", {
        status: 404,
        headers: { ...HEADERS, "Content-Type": "text/plain; charset=utf-8" },
      });
    }
    // GitHub answers 404 for a release that does not exist.
    const [, version, file] = match;
    return new Response(null, {
      status: 302,
      headers: {
        ...HEADERS,
        Location: `https://github.com/tamnd/zan/releases/download/v${version}/${file}`,
      },
    });
  },
};
