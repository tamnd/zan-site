// node --test releases/worker.test.mjs
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { beforeEach, test } from "node:test";

import { checksums, GITHUB, update } from "./worker.mjs";

const sha = (data) => createHash("sha256").update(data).digest("hex");
const ZAN = "zan-x86_64-unknown-linux-musl.tar.gz";

/** The part of R2 that the Worker uses. */
class Bucket {
  files = new Map();
  async put(key, body, options = {}) {
    const text = await new Response(body).text();
    if (options.sha256 && options.sha256 !== sha(text)) throw new Error("wrong checksum");
    this.files.set(key, { text, ...options.httpMetadata });
  }
  async head(key) {
    return this.files.has(key) ? {} : null;
  }
  async get(key) {
    const file = this.files.get(key);
    return file ? { text: async () => file.text } : null;
  }
}

let bucket, github, asked;
const text = (key) => bucket.files.get(key)?.text;

/** Put the release `tag` on GitHub, as the newest one. */
function release(tag) {
  const archive = `the archive of ${tag}`;
  github.latest = tag;
  github[`${tag}/${ZAN}`] = archive;
  github[`${tag}/sha256.sum`] = `${sha(archive)}  ${ZAN}\n`;
  github[`${tag}/sha256.sum.minisig`] = `the signature of ${tag}`;
  github[`${tag}/install.sh`] = `sh ${tag}`;
  github[`${tag}/install.ps1`] = `ps1 ${tag}`;
}

beforeEach(() => {
  bucket = new Bucket();
  github = {};
  asked = [];
  release("v0.6.0");
  globalThis.fetch = async (url) => {
    const at = url.slice(GITHUB.length + 1).replace(/^download\//, "");
    asked.push(at);
    if (at === "latest") {
      const location = `${GITHUB}/tag/${github.latest}`;
      return new Response(null, { status: 302, headers: { location } });
    }
    return at in github ? new Response(github[at]) : new Response("", { status: 404 });
  };
});

test("a release has each file", async () => {
  assert.equal(await update(bucket), "v0.6.0");
  assert.deepEqual([...bucket.files.keys()].sort(), [
    "install.ps1",
    "install.sh",
    "latest",
    "v0.6.0/install.ps1",
    "v0.6.0/install.sh",
    "v0.6.0/sha256.sum",
    "v0.6.0/sha256.sum.minisig",
    `v0.6.0/${ZAN}`,
  ]);
  assert.equal(text("latest"), "v0.6.0\n");
  assert.equal(bucket.files.get(`v0.6.0/${ZAN}`).contentType, "application/gzip");
  assert.match(bucket.files.get(`v0.6.0/${ZAN}`).cacheControl, /immutable/);
  assert.equal(bucket.files.get("latest").cacheControl, "public, max-age=300");
});

test("a second look copies nothing", async () => {
  await update(bucket);
  asked = [];
  await update(bucket);
  assert.deepEqual(asked, ["latest"]);
});

test("the next release keeps the files of the one before", async () => {
  await update(bucket);
  release("v0.6.1");
  await update(bucket);
  assert.equal(text("latest"), "v0.6.1\n");
  assert.equal(text("install.sh"), "sh v0.6.1");
  assert.equal(text("v0.6.0/install.sh"), "sh v0.6.0");
  assert.equal(text(`v0.6.0/${ZAN}`), "the archive of v0.6.0");
});

test("a wrong or missing file stops the copy, and the old release stays", async () => {
  await update(bucket);
  for (const name of [ZAN, "install.ps1", "sha256.sum"]) {
    release("v0.6.1");
    if (name === ZAN) github[`v0.6.1/${ZAN}`] = "something else";
    else delete github[`v0.6.1/${name}`];
    await assert.rejects(update(bucket), name);
    assert.equal(text("latest"), "v0.6.0\n");
    assert.equal(text("install.sh"), "sh v0.6.0");
  }
  release("v0.6.1");
  asked = [];
  assert.equal(await update(bucket), "v0.6.1");
  // The archive is here since the second try.
  assert.ok(!asked.includes(`v0.6.1/${ZAN}`));
});

test("a release without a signature", async () => {
  delete github["v0.6.0/sha256.sum.minisig"];
  assert.equal(await update(bucket), "v0.6.0");
});

test("a tag that is not a version", async () => {
  github.latest = "nightly";
  await assert.rejects(update(bucket));
  assert.equal(bucket.files.size, 0);
});

test("the lines of a checksum file", () => {
  const a = "a".repeat(64);
  const found = checksums(
    `${a}  x.zip\n${a} *y.zip\r\n${a} *dist/z.zip\n${a}  dist/..\nno line\n`,
  );
  assert.deepEqual([...found.keys()], ["x.zip", "y.zip", "z.zip"]);
});
