// Read [{key, tex, display}] as JSON on stdin and write {key: MathML} on stdout.
// tools/build.py calls this script only for formulas that are not in
// tools/math-cache.json.
import temml from "temml";

let input = "";
for await (const chunk of process.stdin) input += chunk;
const out = {};
for (const { key, tex, display } of JSON.parse(input)) {
  out[key] = temml.renderToString(tex, {
    displayMode: display,
    annotate: true,
    throwOnError: true,
  });
}
process.stdout.write(JSON.stringify(out));
