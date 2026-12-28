// Copies each new zan release from GitHub to a public bucket, so that
// zan and its installers can be downloaded while GitHub is down:
//
//   https://releases.zan.tamnd.com/v0.5.0/zan-x86_64-apple-darwin.tar.gz
//   https://releases.zan.tamnd.com/install.sh    of the newest release
//   https://releases.zan.tamnd.com/latest        its tag, as text: v0.5.0
//
// The bucket answers on this domain without a Worker, because an account has a
// limit on the requests to its Workers in a day. The file names have the form
// of the download URLs on GitHub, so https://releases.zan.tamnd.com works as
// ZAN_INSTALLER_DOWNLOAD_URL.
//
// `zan self update` checks the signature of sha256.sum, so it does not trust
// this copy. An installer has no signature. Somebody who runs one from here
// trusts this domain, as they do with zan.tamnd.com.

export const GITHUB = "https://github.com/tamnd/zan/releases";

const TAG = /^v\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?$/;
const NAME = /^[0-9A-Za-z_][0-9A-Za-z_.-]*$/;
const INSTALLERS = ["install.sh", "install.ps1"];

const FOREVER = "public, max-age=31536000, immutable";
const SHORT = "public, max-age=300";

function metadata(name, cacheControl) {
  let contentType = "text/plain; charset=utf-8";
  if (name.endsWith(".tar.gz")) contentType = "application/gzip";
  if (name.endsWith(".zip")) contentType = "application/zip";
  if (name.endsWith(".json")) contentType = "application/json";
  return { httpMetadata: { contentType, cacheControl } };
}

/** The checksums in a `sha256.sum`, by file name. */
export function checksums(sums) {
  const found = new Map();
  for (const line of sums.split("\n")) {
    const match = line.trim().match(/^([0-9a-f]{64})\s+\*?(?:.*\/)?([^/\s]+)$/);
    if (match && NAME.test(match[2])) found.set(match[2], match[1]);
  }
  return found;
}

/** A file of a release on GitHub, or null if the release does not have it. */
async function download(tag, name) {
  const answer = await fetch(`${GITHUB}/download/${tag}/${name}`);
  if (answer.status === 404) return null;
  if (!answer.ok) throw new Error(`GitHub gave ${answer.status} for ${tag}/${name}`);
  return answer;
}

async function needed(tag, name) {
  const answer = await download(tag, name);
  if (!answer) throw new Error(`${tag} has no ${name}`);
  return answer;
}

/** The tag of the newest release on GitHub. */
async function newestTag() {
  const answer = await fetch(`${GITHUB}/latest`, { redirect: "manual" });
  const tag = (answer.headers.get("location") ?? "").split("/tag/")[1] ?? "";
  if (!TAG.test(tag)) throw new Error(`GitHub gave ${answer.status} and no tag`);
  return tag;
}

/**
 * Copy the newest release, if it is not here yet. Returns its tag. After a
 * failure, the next call goes on with the files that are not here yet.
 */
export async function update(files) {
  const tag = await newestTag();
  const now = await files.get("latest");
  if (now && (await now.text()).trim() === tag) return tag;

  const sums = await (await needed(tag, "sha256.sum")).text();
  for (const [name, sha256] of checksums(sums)) {
    const key = `${tag}/${name}`;
    if (await files.head(key)) continue;
    const { body } = await needed(tag, name);
    // R2 refuses the file if the checksum is wrong.
    await files.put(key, body, { sha256, ...metadata(name, FOREVER) });
  }
  // Releases up to 0.5.0 have no signature.
  const signature = await download(tag, "sha256.sum.minisig");
  if (signature) {
    const text = await signature.text();
    await files.put(`${tag}/sha256.sum.minisig`, text, metadata("", FOREVER));
  }
  const installers = [];
  for (const name of INSTALLERS) installers.push([name, await (await needed(tag, name)).text()]);
  for (const [name, text] of installers) {
    await files.put(`${tag}/${name}`, text, metadata(name, FOREVER));
  }
  await files.put(`${tag}/sha256.sum`, sums, metadata("", FOREVER));

  // Only now, when all its files are here, is this the newest release.
  for (const [name, text] of installers) await files.put(name, text, metadata(name, SHORT));
  await files.put("latest", `${tag}\n`, metadata("latest", SHORT));
  return tag;
}

export default {
  async scheduled(_event, env) {
    console.log(`newest release: ${await update(env.FILES)}`);
  },
};
