// Chạy odrl-validator (Molino-Peña et al. 2026) trên từng tệp Turtle; in {tệp: {valid, violations, warnings, conflicts}}.
import { createRequire } from "module"; import fs from "fs";
const req = createRequire(process.env.ODRL_JS + "/x.js");
const { ODRLValidator } = req("odrl-validator"); const { Parser } = req("n3");
// EXT_PROFILE: hồ sơ ODRL (Turtle) khai báo từ vựng thêm; công cụ từ bản 0.2.0 mới nhận hồ sơ.
const prof = process.env.EXT_PROFILE ? [{ uri: process.env.EXT_PROFILE_URI, quads: new Parser().parse(fs.readFileSync(process.env.EXT_PROFILE, "utf8")) }] : [];
const out = {}; const v = new ODRLValidator(prof.length ? { profiles: prof } : undefined);
for (const f of process.argv.slice(2)) {
  try {
    const q = new Parser().parse(fs.readFileSync(f, "utf8")), t = performance.now(); const r = await v.validate(q); const ms = performance.now() - t; const s = r.validationResults ?? [];
    const n = (k) => s.filter((x) => JSON.stringify(x).includes(k)).length;
    out[f] = { valid: r.valid, ms, violations: n("Violation"), warnings: n("Warning"), conflicts: (r.conflicts ?? []).map((c) => c.message), sample: s.slice(0, 3).map((x) => x.message ?? x) };
  } catch (e) { out[f] = { error: String(e).slice(0, 200) }; }
}
console.log("@@" + JSON.stringify(out));
