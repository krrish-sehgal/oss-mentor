/* Build the oss-mentor v0 deck. Run with:
 *   NODE_PATH=/tmp/ppttest/node_modules node scripts/build_deck.js
 * Uses the pptx skill's apply_theme.js and validate/slide_text scripts for QA.
 */
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/Users/KRRISH/.claude/skills/synced/56ce43ea-81f8-4bc7-b691-8c15a36303f1_33f68b1a-509a-4002-8a1d-56e4f1093341/pptx/scripts/apply_theme.js");

const OUT = path.join(__dirname, "..", "oss-mentor-deck.pptx");

const FONT_HEAD = "Cambria";
const FONT_BODY = "Calibri";
const MONO = "Courier New";

const C = {
  ink: "12162B",
  rail: "1B2040",
  navy2: "242A52",
  navyLine: "3A4175",
  paper: "F6F7FB",
  white: "FFFFFF",
  blue: "2D4EF5",
  blueDeep: "1F3BD1",
  blueSoft: "EAEEFF",
  amber: "FFB02E",
  amberSoft: "FFF2DB",
  amberDark: "8A5A00",
  green: "0F9468",
  greenSoft: "E3F4EE",
  periwinkle: "CADCFC",
  softText: "B9C0E4",
  muted: "60657F",
  softMuted: "8D92A8",
  line: "DFE3EF",
};

const THEME = {
  name: "oss-mentor",
  headFontFace: FONT_HEAD,
  bodyFontFace: FONT_BODY,
  colors: {
    dk1: C.ink,
    lt1: C.white,
    dk2: C.rail,
    lt2: C.paper,
    accent1: C.blue,
    accent2: C.amber,
    accent3: C.green,
    accent4: "8B93FF",
    accent5: "5B6CFF",
    accent6: "94A3B8",
    hlink: C.blue,
    folHlink: "6D63FF",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "oss-mentor";
pres.subject = "An AI mentor for students entering open source";
pres.author = "oss-mentor";
pres.company = "oss-mentor";
pres.theme = { headFontFace: FONT_HEAD, bodyFontFace: FONT_BODY };

const S = pres.ShapeType;

// ── Layouts ──────────────────────────────────────────────────────
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.rail },
  objects: [
    {
      placeholder: {
        options: {
          name: "title", type: "title",
          x: 0.8, y: 1.55, w: 9.6, h: 1.15,
          fontSize: 56, bold: true, color: C.white, fontFace: FONT_HEAD,
          align: "left", valign: "middle", margin: 0,
        },
      },
    },
    {
      placeholder: {
        options: {
          name: "subtitle", type: "body",
          x: 0.8, y: 2.82, w: 7.4, h: 0.75,
          fontSize: 24, color: C.periwinkle, fontFace: FONT_BODY,
          align: "left", valign: "top", margin: 0,
        },
      },
    },
    {
      text: {
        text: "oss-mentor",
        options: { x: 0.8, y: 0.55, w: 3, h: 0.32, fontSize: 13, bold: true, color: C.white, fontFace: FONT_HEAD, margin: 0, isTextBox: true },
      },
    },
  ],
});

pres.defineSlideMaster({
  title: "CONTENT_LIGHT",
  background: { color: C.paper },
  objects: [
    {
      placeholder: {
        options: {
          name: "title", type: "title",
          x: 0.7, y: 0.42, w: 11.9, h: 0.8,
          fontSize: 34, bold: true, color: C.ink, fontFace: FONT_HEAD,
          align: "left", valign: "middle", margin: 0,
        },
      },
    },
    {
      text: {
        text: "oss-mentor",
        options: { x: 0.7, y: 7.06, w: 2, h: 0.24, fontSize: 9.5, color: C.muted, fontFace: FONT_BODY, margin: 0, isTextBox: true },
      },
    },
  ],
  slideNumber: { x: 12.15, y: 7.04, w: 0.48, h: 0.24, fontSize: 9.5, color: C.muted, fontFace: FONT_BODY, align: "right" },
});

pres.defineSlideMaster({
  title: "CONTENT_DARK",
  background: { color: C.rail },
  objects: [
    {
      placeholder: {
        options: {
          name: "title", type: "title",
          x: 0.7, y: 0.42, w: 11.9, h: 0.8,
          fontSize: 34, bold: true, color: C.white, fontFace: FONT_HEAD,
          align: "left", valign: "middle", margin: 0,
        },
      },
    },
    {
      text: {
        text: "oss-mentor",
        options: { x: 0.7, y: 7.06, w: 2, h: 0.24, fontSize: 9.5, color: C.softText, fontFace: FONT_BODY, margin: 0, isTextBox: true },
      },
    },
  ],
  slideNumber: { x: 12.15, y: 7.04, w: 0.48, h: 0.24, fontSize: 9.5, color: C.softText, fontFace: FONT_BODY, align: "right" },
});

pres.defineSlideMaster({
  title: "CLOSING_DARK",
  background: { color: C.rail },
  objects: [
    {
      placeholder: {
        options: {
          name: "title", type: "title",
          x: 0.8, y: 1.95, w: 8.6, h: 2.35,
          fontSize: 54, bold: true, color: C.white, fontFace: FONT_HEAD,
          align: "left", valign: "top", margin: 0,
        },
      },
    },
    {
      placeholder: {
        options: {
          name: "subtitle", type: "body",
          x: 0.8, y: 4.65, w: 9.6, h: 0.6,
          fontSize: 22, color: C.periwinkle, fontFace: FONT_BODY,
          align: "left", valign: "top", margin: 0,
        },
      },
    },
    {
      text: {
        text: "oss-mentor",
        options: { x: 0.8, y: 0.55, w: 3, h: 0.32, fontSize: 13, bold: true, color: C.white, fontFace: FONT_HEAD, margin: 0, isTextBox: true },
      },
    },
  ],
});

// ── Helpers ──────────────────────────────────────────────────────
function box(slide, x, y, w, h, fill, opts = {}) {
  slide.addShape(S.roundRect, {
    x, y, w, h,
    rectRadius: opts.radius ?? 0.12,
    fill: { color: fill },
    line: opts.line ? { color: opts.line, width: opts.lineWidth ?? 1 } : { color: fill, width: 0.25 },
    ...(opts.shadow
      ? { shadow: { type: "outer", color: "1B2040", opacity: 0.12, blur: 10, offset: 2, angle: 90 } }
      : {}),
    objectName: opts.name,
  });
}

function txt(slide, text, x, y, w, h, opts = {}) {
  slide.addText(text, {
    x, y, w, h,
    isTextBox: true,
    margin: 0,
    fontFace: FONT_BODY,
    fontSize: 14,
    color: C.ink,
    valign: "top",
    ...opts,
  });
}

function pill(slide, text, x, y, w, h, fill, color, opts = {}) {
  box(slide, x, y, w, h, fill, { radius: opts.radius ?? h / 2 });
  slide.addText(text, {
    x, y, w, h,
    isTextBox: true,
    margin: 0,
    fontFace: opts.mono ? MONO : FONT_BODY,
    fontSize: opts.fontSize ?? 10.5,
    bold: opts.bold ?? true,
    color,
    align: "center",
    valign: "middle",
  });
}

function tile(slide, label, x, y, size, fill, color, fontSize = 13) {
  box(slide, x, y, size, size, fill, { radius: 0.11 });
  slide.addText(label, {
    x, y, w: size, h: size,
    isTextBox: true,
    margin: 0,
    fontFace: FONT_BODY,
    fontSize, bold: true, color,
    align: "center", valign: "middle",
  });
}

function arrow(slide, x, y, w, color = C.softMuted, size = 20) {
  slide.addText("→", {
    x, y, w, h: 0.45,
    isTextBox: true, margin: 0,
    fontFace: FONT_BODY, fontSize: size, bold: true,
    color, align: "center", valign: "middle",
  });
}

// ── 1 · Title ────────────────────────────────────────────────────
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Opening" });
  s.addText("oss-mentor", { placeholder: "title" });
  s.addText("An AI mentor for students entering open source", { placeholder: "subtitle" });

  txt(s, "From picking your first org to shipping a GSoC proposal — three specialist agents working from one persistent memory.", 0.8, 3.78, 6.45, 1.0, {
    fontSize: 16, color: C.periwinkle, lineSpacingMultiple: 1.18,
  });

  pill(s, "Mentor · Lead", 0.8, 5.12, 1.5, 0.34, C.amber, C.ink, { fontSize: 11 });
  pill(s, "Org Finder", 2.42, 5.12, 1.22, 0.34, C.blue, C.white, { fontSize: 11 });
  pill(s, "Proposal Writer", 3.76, 5.12, 1.5, 0.34, C.navy2, C.periwinkle, { fontSize: 11 });

  txt(s, "v0 · working prototype · December 2026", 0.8, 6.5, 5.5, 0.3, { fontSize: 12, color: C.softMuted });

  // Right: memory card mock
  box(s, 7.85, 1.38, 4.75, 4.72, C.navy2, { radius: 0.16, line: C.navyLine, lineWidth: 1 });
  s.addText("user_memory.md", { x: 8.15, y: 1.62, w: 3.0, h: 0.3, isTextBox: true, margin: 0, fontFace: MONO, fontSize: 12.5, color: C.periwinkle, bold: true });
  s.addShape(S.ellipse, { x: 11.72, y: 1.69, w: 0.16, h: 0.16, fill: { color: C.green }, line: { color: C.green, width: 0.25 } });
  txt(s, "synced", 11.91, 1.64, 0.6, 0.24, { fontSize: 9.5, color: C.softText });

  box(s, 8.15, 2.12, 4.15, 3.62, C.ink, { radius: 0.12 });
  const rows = [
    ["stage", "intermediate"],
    ["target", "GSoC 2027 · SymPy"],
    ["time", "6 hrs / week"],
    ["recent", "2 merged PRs"],
    ["[ ]", "comment on sympy/sympy#12345"],
    ["[x]", "add tests to open PR · merged"],
    ["people", "Priya — GSoC 2025, replied"],
    ["blocker", "scope of parser change"],
  ];
  let ry = 2.32;
  for (const [k, v] of rows) {
    const done = k === "[x]";
    s.addText([
      { text: k, options: { fontFace: MONO, fontSize: 11, color: C.amber, bold: true } },
      { text: "  " + v, options: { fontFace: FONT_BODY, fontSize: 12.5, color: done ? C.softMuted : C.white, strike: done ? "sngStrike" : undefined } },
    ], { x: 8.38, y: ry, w: 3.75, h: 0.32, isTextBox: true, margin: 0, valign: "middle", fit: "shrink" });
    ry += 0.4;
  }
  txt(s, "fed to every agent on every turn", 0.8, 0.55, 5.5, 0.3, { fontSize: 12, color: C.softMuted });

  s.addNotes(
    "oss-mentor is an AI mentor for students trying to get into open source. It's a single chat workspace with three agents — a lead Mentor, an Org Finder, and a Proposal Writer — working from one persistent memory file per student. The v0 is running today: it picks orgs from live GitHub activity, finds GSoC alumni, and plans proposals from a real guide."
  );
}

// ── 2 · The gap ──────────────────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "Opening" });
  s.addText("Open source is open. Starting isn't.", { placeholder: "title" });

  const cards = [
    { x: 0.7, label: "Direction", tint: C.amberSoft, labelColor: C.amberDark, title: "Which org?", body: "Hundreds of orgs look similar from the outside. Activity, mentors and starter issues are invisible." },
    { x: 4.8, label: "First step", tint: C.blueSoft, labelColor: C.blueDeep, title: "What do I do first?", body: "Good-first issues are buried in labels, stale threads and contributor guides nobody reads." },
    { x: 8.9, label: "Feedback", tint: C.greenSoft, labelColor: C.green, title: "Am I on track?", body: "Advice is generic. Nobody remembers what you've tried, shipped or asked." },
  ];
  for (const c of cards) {
    box(s, c.x, 1.68, 3.72, 3.38, C.white, { radius: 0.16, line: C.line });
    pill(s, c.label, c.x + 0.32, 2.0, c.label.length * 0.085 + 0.38, 0.3, c.tint, c.labelColor, { fontSize: 10.5 });
    txt(s, c.title, c.x + 0.32, 2.56, 3.08, 0.65, { fontFace: FONT_HEAD, fontSize: 25, bold: true, color: C.ink, fit: "shrink" });
    txt(s, c.body, c.x + 0.32, 3.35, 3.08, 1.4, { fontSize: 14, color: C.muted, lineSpacingMultiple: 1.2 });
  }

  box(s, 0.7, 5.42, 11.93, 1.22, C.rail, { radius: 0.14 });
  txt(s, "Students don't need another list. They need a mentor that knows their work — and what's next.", 1.1, 5.68, 11.1, 0.7, {
    fontFace: FONT_HEAD, fontSize: 19, bold: true, color: C.white, valign: "middle",
  });
  s.addNotes(
    "The problem is not a shortage of repos — it's the gap between wanting to contribute and knowing what to do next. Three questions block beginners: which org, what first step, and whether their work is good enough. Existing advice is generic and has no memory of the student."
  );
}

// ── 3 · Three agents ─────────────────────────────────────────────
pres.addSection({ title: "The agents" });
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "The agents" });
  s.addText("Three agents, one mentor", { placeholder: "title" });
  txt(s, "You talk to the lead Mentor. It answers directly, or hands the task to the specialist that fits — and the handoff is visible in chat.", 0.7, 1.3, 11.9, 0.38, {
    fontSize: 14.5, color: C.muted,
  });

  // Mentor card
  box(s, 0.7, 1.9, 4.55, 4.62, C.rail, { radius: 0.16 });
  pill(s, "Lead", 1.0, 2.14, 0.68, 0.28, C.amber, C.ink, { fontSize: 10.5 });
  txt(s, "Mentor", 1.0, 2.56, 3.9, 0.6, { fontFace: FONT_HEAD, fontSize: 30, bold: true, color: C.white });
  txt(s, "Answers anything you're stuck on.", 1.0, 3.16, 3.9, 0.35, { fontSize: 15, color: C.periwinkle, bold: true });
  txt(s, "•  PR reviews, maintainer replies, program strategy, weekly planning\n•  Routes clear org or proposal asks to a specialist\n•  Has every tool and the full user memory", 1.0, 3.72, 3.92, 1.7, {
    fontSize: 13.5, color: "D7DCF5", lineSpacingMultiple: 1.45,
  });
  txt(s, "Default agent. Pick it when you don't know where to start.", 1.0, 5.78, 3.9, 0.45, { fontSize: 12, color: C.softText, italic: true });

  // arrows
  arrow(s, 5.33, 2.55, 0.34, C.blue, 20);
  arrow(s, 5.33, 4.95, 0.34, C.blue, 20);

  // Org Finder card
  box(s, 5.72, 1.9, 6.91, 2.18, C.white, { radius: 0.16, line: C.line, shadow: true });
  tile(s, "OF", 6.02, 2.2, 0.56, C.blueSoft, C.blueDeep, 13);
  txt(s, "Org Finder", 6.78, 2.16, 5.5, 0.42, { fontFace: FONT_HEAD, fontSize: 21, bold: true, color: C.ink });
  txt(s, "Find your best org and first issues.", 6.78, 2.58, 5.5, 0.3, { fontSize: 13.5, color: C.blueDeep, bold: true });
  txt(s, "•  30 curated GSoC orgs matched to your skills and interests\n•  Live GitHub signals: open good-first issues, merged PRs, active repos\n•  Returns 5 orgs, a reason for each, and 1–2 starter issues to open today", 6.78, 2.98, 5.55, 0.95, {
    fontSize: 12.5, color: C.muted, lineSpacingMultiple: 1.25,
  });

  // Proposal Writer card
  box(s, 5.72, 4.24, 6.91, 2.28, C.white, { radius: 0.16, line: C.line, shadow: true });
  tile(s, "PW", 6.02, 4.54, 0.56, C.amberSoft, C.amberDark, 13);
  txt(s, "Proposal Writer", 6.78, 4.5, 5.5, 0.42, { fontFace: FONT_HEAD, fontSize: 21, bold: true, color: C.ink });
  txt(s, "Draft with all the context.", 6.78, 4.92, 5.5, 0.3, { fontSize: 13.5, color: C.amberDark, bold: true });
  txt(s, "•  Carries the proposal guide, the org's GSoC history and recent alumni to ask\n•  Returns a tailored outline, a this-month plan, a timeline and the top 3 fixes\n•  Can reach out loud: drafts the outreach message for alumni or mentors", 6.78, 5.32, 5.55, 1.05, {
    fontSize: 12.5, color: C.muted, lineSpacingMultiple: 1.25,
  });

  txt(s, "Handoff shows up in chat:  “Mentor handed off to Org Finder.”", 0.7, 6.68, 8.0, 0.28, { fontSize: 12, color: C.muted, italic: true });
  s.addNotes(
    "The platform is deliberately split into three agents. Mentor is the lead and default: it handles anything you're stuck on. When the ask is clearly org matching or proposal drafting, the Mentor router hands off to the specialist, and the user sees that handoff in the chat. Each specialist has a smaller tool set so answers stay focused."
  );
}

// ── 4 · Org Finder ───────────────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "The agents" });
  s.addText("Find the org that's actually alive", { placeholder: "title" });

  const rows = [
    { y: 1.62, title: "Matched to you", body: "Share your languages, interests, or just your GitHub username. Your profile is read from memory." },
    { y: 2.82, title: "Live GitHub truth", body: "Open good-first issues, merged PRs in the last 90 days, and active repos — refreshed from the API." },
    { y: 4.02, title: "A way in today", body: "Every recommendation ships with direct links to starter issues so there's no excuse to stall." },
  ];
  for (const r of rows) {
    txt(s, r.title, 0.7, r.y, 5.3, 0.38, { fontFace: FONT_HEAD, fontSize: 19, bold: true, color: C.ink });
    txt(s, r.body, 0.7, r.y + 0.4, 5.25, 0.7, { fontSize: 13.5, color: C.muted, lineSpacingMultiple: 1.18 });
  }

  const stats = [
    { x: 0.7, value: "30", label: "curated GSoC orgs" },
    { x: 2.5, value: "4", label: "tech categories" },
    { x: 4.15, value: "100%", label: "live GitHub stats" },
  ];
  for (const st of stats) {
    txt(s, st.value, st.x, 5.45, 1.8, 0.55, { fontFace: FONT_HEAD, fontSize: 30, bold: true, color: C.blueDeep });
    txt(s, st.label, st.x, 6.02, 1.85, 0.3, { fontSize: 11.5, color: C.muted });
  }

  // Example result card
  box(s, 6.4, 1.62, 6.23, 4.86, C.white, { radius: 0.16, line: C.line, shadow: true });
  pill(s, "Ranked #1", 6.7, 1.86, 0.92, 0.28, C.blueSoft, C.blueDeep, { fontSize: 10.5 });
  txt(s, "real output from the v0", 10.55, 1.9, 1.85, 0.24, { fontSize: 10.5, color: C.softMuted, align: "right" });
  txt(s, "OWASP Foundation", 6.7, 2.3, 5.6, 0.48, { fontFace: FONT_HEAD, fontSize: 26, bold: true, color: C.ink });
  txt(s, "github.com/OWASP", 6.7, 2.8, 3.0, 0.28, { fontFace: MONO, fontSize: 12.5, color: C.muted });
  pill(s, "Python", 6.7, 3.18, 0.85, 0.28, C.blueSoft, C.blueDeep, { fontSize: 10.5 });
  pill(s, "JavaScript", 7.65, 3.18, 1.05, 0.28, C.blueSoft, C.blueDeep, { fontSize: 10.5 });

  s.addShape(S.line, { x: 6.7, y: 3.68, w: 5.63, h: 0, line: { color: C.line, width: 1 } });

  txt(s, "53", 6.7, 3.86, 1.8, 0.45, { fontFace: FONT_HEAD, fontSize: 26, bold: true, color: C.ink });
  txt(s, "open good-first issues", 6.7, 4.32, 2.6, 0.28, { fontSize: 11.5, color: C.muted });
  txt(s, "4,055", 9.35, 3.86, 2.9, 0.45, { fontFace: FONT_HEAD, fontSize: 26, bold: true, color: C.ink });
  txt(s, "PRs merged in 90 days", 9.35, 4.32, 2.9, 0.28, { fontSize: 11.5, color: C.muted });

  txt(s, "Starter issues", 6.7, 4.78, 3.0, 0.26, { fontSize: 11.5, color: C.muted, bold: true });
  const issues = [
    { y: 5.08, repo: "OWASP/cve-lite-cli", title: "Check maintenance looks up npm aliases" },
    { y: 5.66, repo: "OWASP/cve-lite-cli", title: "Yarn Berry counts a fix blocked by root resolutions pin" },
  ];
  for (const it of issues) {
    box(s, 6.7, it.y, 5.63, 0.5, C.paper, { radius: 0.09 });
    txt(s, it.title, 6.88, it.y + 0.06, 5.3, 0.22, { fontSize: 12, color: C.ink, bold: true, fit: "shrink" });
    txt(s, it.repo, 6.88, it.y + 0.27, 4.0, 0.18, { fontSize: 10.5, color: C.muted });
  }
  txt(s, "Example screenshot from the running app — not a mock-up.", 6.4, 6.6, 6.2, 0.24, { fontSize: 10.5, color: C.softMuted });

  s.addNotes(
    "Org Finder is the beginner flow. It scores 30 curated GSoC orgs by skill overlap and live GitHub signals — open good-first issues, merged PRs in the last 90 days, and recent repo activity — then hands back the top five orgs with a reason and starter issue links. This slide shows real output from the v0 for a Python and JavaScript profile: OWASP topped the list with 53 open good-first issues and over 4,000 merged PRs in 90 days."
  );
}

// ── 5 · Proposal Writer ──────────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "The agents" });
  s.addText("A proposal with receipts", { placeholder: "title" });
  txt(s, "The Proposal Writer carries every piece of context a GSoC proposal needs:", 0.7, 1.3, 5.6, 0.4, { fontSize: 14.5, color: C.muted });

  const ctx = [
    { y: 1.86, tile: "G", fill: C.blueSoft, color: C.blueDeep, title: "The guide", body: "11 sections, a quality checklist, common rejection reasons, and a month-by-month timing plan." },
    { y: 3.02, tile: "O", fill: C.amberSoft, color: C.amberDark, title: "The org", body: "Tech tags and recent GSoC project titles pulled from the public archive." },
    { y: 4.18, tile: "P", fill: C.greenSoft, color: C.green, title: "The people", body: "714 GSoC contributors from 2024–2026, with public project links to ask for feedback." },
  ];
  for (const r of ctx) {
    tile(s, r.tile, 0.7, r.y, 0.56, r.fill, r.color, 15);
    txt(s, r.title, 1.46, r.y - 0.03, 4.5, 0.36, { fontFace: FONT_HEAD, fontSize: 19, bold: true, color: C.ink });
    txt(s, r.body, 1.46, r.y + 0.36, 4.45, 0.72, { fontSize: 13.5, color: C.muted, lineSpacingMultiple: 1.18 });
  }

  // Right: this-month card
  box(s, 6.4, 1.62, 6.23, 4.86, C.white, { radius: 0.16, line: C.line, shadow: true });
  txt(s, "This month · SymPy", 6.7, 1.88, 3.9, 0.34, { fontFace: FONT_HEAD, fontSize: 18, bold: true, color: C.ink });
  pill(s, "Proposal plan", 10.55, 1.86, 1.25, 0.28, C.amberSoft, C.amberDark, { fontSize: 10.5 });

  const steps = [
    ["Contribute", "Ship one merged PR; read the repo's issues and recent PRs."],
    ["Shape the idea", "Test the scope with mentors and recent alumni."],
    ["Draft", "Fill every guide section with real files, issues and links."],
    ["Revise", "Tighten the week-by-week timeline and add buffer weeks."],
    ["Submit early", "Before the deadline — not in the last hour."],
  ];
  const nodeX = 6.72;
  s.addShape(S.line, { x: nodeX + 0.17, y: 2.62, w: 0, h: 3.05, line: { color: C.line, width: 1.5, dashType: "dash" } });
  steps.forEach(([title, body], i) => {
    const y = 2.48 + i * 0.69;
    s.addShape(S.ellipse, { x: nodeX, y, w: 0.34, h: 0.34, fill: { color: i === 4 ? C.amber : C.blue }, line: { color: i === 4 ? C.amber : C.blue, width: 0.25 } });
    s.addText(String(i + 1), {
      x: nodeX, y, w: 0.34, h: 0.34, isTextBox: true, margin: 0,
      fontFace: FONT_BODY, fontSize: 11, bold: true, color: i === 4 ? C.ink : C.white,
      align: "center", valign: "middle",
    });
    txt(s, title, 7.25, y - 0.02, 5.1, 0.26, { fontSize: 13.5, bold: true, color: C.ink });
    txt(s, body, 7.25, y + 0.24, 5.1, 0.28, { fontSize: 11.5, color: C.muted, fit: "shrink" });
  });

  txt(s, "Top 3 fixes: map every deliverable to a week · add buffer · cite real issues.", 6.7, 6.02, 5.65, 0.3, { fontSize: 11.5, color: C.blueDeep, bold: true });
  txt(s, "Public GSoC archive data only — no private contact details.", 0.7, 6.6, 5.4, 0.26, { fontSize: 10.5, color: C.softMuted });

  s.addNotes(
    "Proposal Writer is the final-stage specialist. It pulls three kinds of context: the proposal guide and rubric, the org's tech tags and recent GSoC projects, and recent GSoC alumni from that org to ask for feedback. Output is an outline, a this-month plan, a week-by-week timeline, and the top fixes. Everything is grounded in public archive data — we never fabricate contact details."
  );
}

// ── 6 · Memory ───────────────────────────────────────────────────
pres.addSection({ title: "Memory & architecture" });
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "Memory & architecture" });
  s.addText("Memory that compounds", { placeholder: "title" });

  // Left: persona card mock
  box(s, 0.7, 1.62, 6.05, 4.86, C.white, { radius: 0.16, line: C.line, shadow: true });
  txt(s, "user_memory.md", 1.0, 1.86, 3.0, 0.28, { fontFace: MONO, fontSize: 12.5, color: C.muted, bold: true });
  pill(s, "injected every turn", 5.15, 1.84, 1.35, 0.28, C.blueSoft, C.blueDeep, { fontSize: 10 });

  box(s, 1.0, 2.28, 5.45, 3.62, C.paper, { radius: 0.11, line: C.line });
  const lines = [
    ["stage", "intermediate", false],
    ["time_budget", "6 hrs / week", false],
    ["target", "GSoC 2027 · SymPy", false],
    ["Tasks", "", false],
    ["[ ]", "comment on sympy/sympy#12345 · due 16 Dec", false],
    ["[x]", "add tests to open PR · merged", true],
    ["People", "Priya — SymPy GSoC 2025, replied", false],
    ["Blocker", "scope of parser change", false],
    ["Session", "Call with Priya: mentors value a merged PR", false],
  ];
  let y = 2.44;
  for (const [k, v, done] of lines) {
    if (k === "Tasks") {
      s.addText("Tasks", { x: 1.2, y, w: 1.2, h: 0.26, isTextBox: true, margin: 0, fontFace: FONT_HEAD, fontSize: 12.5, bold: true, color: C.ink });
    } else {
      s.addText([
        { text: k.padEnd(12, " "), options: { fontFace: MONO, fontSize: 10.5, color: k.startsWith("[") ? C.amberDark : C.blueDeep, bold: true } },
        { text: v, options: { fontFace: FONT_BODY, fontSize: 12, color: done ? C.softMuted : C.ink, strike: done ? "sngStrike" : undefined } },
      ], { x: 1.2, y, w: 5.05, h: 0.28, isTextBox: true, margin: 0, valign: "middle", fit: "shrink" });
    }
    y += k === "Tasks" ? 0.32 : 0.36;
  }
  txt(s, "Raw notes live in notes/*.md · every change is appended to events.jsonl.", 1.0, 6.04, 5.45, 0.26, { fontSize: 10.5, color: C.softMuted });

  // Right: inputs
  const inputs = [
    { y: 1.62, tile: "GH", fill: C.blueSoft, color: C.blueDeep, title: "GitHub sync", body: "Languages, active repos, merged PR count, and recent PRs with merged / open / closed state." },
    { y: 3.22, tile: "ME", fill: C.amberSoft, color: C.amberDark, title: "Pasted notes", body: "Meeting or call notes become a summary, decisions, people, blockers and tasks." },
    { y: 4.82, tile: "AI", fill: C.greenSoft, color: C.green, title: "Chat turns", body: "A background extractor saves only new durable facts and updates tasks as progress is reported." },
  ];
  for (const r of inputs) {
    box(s, 7.05, r.y, 5.58, 1.4, C.white, { radius: 0.14, line: C.line, shadow: true });
    tile(s, r.tile, 7.32, r.y + 0.24, 0.5, r.fill, r.color, 12);
    txt(s, r.title, 8.0, r.y + 0.2, 4.35, 0.32, { fontFace: FONT_HEAD, fontSize: 17, bold: true, color: C.ink });
    txt(s, r.body, 8.0, r.y + 0.54, 4.4, 0.76, { fontSize: 12, color: C.muted, lineSpacingMultiple: 1.15 });
  }
  txt(s, "The agents see the whole persona card every turn — and can add or complete tasks directly.", 7.05, 6.42, 5.55, 0.36, { fontSize: 12, color: C.muted, italic: true, fit: "shrink" });
  s.addNotes(
    "This is the part that makes recommendations feel personal. Every student has one markdown memory file with structured facts in frontmatter and sections for goals, GitHub activity, current tasks, people, mentor notes and pasted session notes. It is filled three ways: GitHub sync, pasted meeting notes, and a background extractor that runs after chat turns. Raw notes and an event ledger are kept separately so nothing is lost and we can audit or compact later. The whole card is injected into every prompt, and agents can add or complete tasks."
  );
}

// ── 7 · Under the hood (dark) ────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CONTENT_DARK", sectionTitle: "Memory & architecture" });
  s.addText("Under the hood", { placeholder: "title" });
  txt(s, "One FastAPI service, no database, no auth in v0 — every answer is grounded in tools and files.", 0.7, 1.32, 11.9, 0.36, {
    fontSize: 14.5, color: C.periwinkle,
  });

  const boxes = [
    ["Web chat", "One page: agents, chat, paste notes"],
    ["FastAPI", "/api/chat · /api/notes · /api/memory"],
    ["Mentor router", "answers, or hands off to a specialist"],
    ["Specialist + tools", "org matching, alumni, proposal, tasks"],
    ["Grounded data", "GSoC archive, GitHub API, memory files"],
  ];
  const bw = 2.098, gap = 0.36;
  boxes.forEach(([title, body], i) => {
    const x = 0.7 + i * (bw + gap);
    box(s, x, 2.05, bw, 1.55, C.navy2, { radius: 0.12, line: C.navyLine, lineWidth: 1 });
    txt(s, title, x + 0.18, 2.26, bw - 0.36, 0.32, { fontFace: FONT_HEAD, fontSize: 14.5, bold: true, color: C.white });
    txt(s, body, x + 0.18, 2.64, bw - 0.36, 0.8, { fontSize: 11.5, color: C.softText, lineSpacingMultiple: 1.15 });
    if (i < boxes.length - 1) arrow(s, x + bw + 0.045, 2.58, 0.27, C.periwinkle, 18);
  });

  const cards = [
    ["Public GSoC archive", "30 curated orgs · 714 alumni projects from 2024–2026 · tech tags and recent project titles."],
    ["Live GitHub signals", "Open good-first issues · PRs merged in 90 days · active repos · the student's recent PRs."],
    ["Markdown memory", "One persona card per user · task list with due dates · raw notes and append-only ledger."],
  ];
  const cw = 3.8, cgap = 0.265;
  cards.forEach(([title, body], i) => {
    const x = 0.7 + i * (cw + cgap);
    box(s, x, 4.0, cw, 2.05, C.navy2, { radius: 0.14, line: C.navyLine, lineWidth: 1 });
    txt(s, title, x + 0.26, 4.24, cw - 0.52, 0.34, { fontFace: FONT_HEAD, fontSize: 17, bold: true, color: C.white });
    txt(s, body, x + 0.26, 4.68, cw - 0.52, 1.15, { fontSize: 12.5, color: C.softText, lineSpacingMultiple: 1.2 });
  });

  txt(s, "Stack: FastAPI · Gemini 3.5 Flash Lite · GSoC archive API · GitHub API / gh CLI · python-dotenv", 0.7, 6.42, 11.9, 0.3, {
    fontSize: 12, color: C.softText,
  });
  s.addNotes(
    "Architecturally the whole thing is intentionally small: a single FastAPI service serving one page, a router that chooses the agent, tools that read JSON snapshots and the user's markdown memory, and grounded data from the GSoC archive API plus the GitHub API. No database and no auth in v0. The model is Gemini 3.5 Flash Lite — the cheap basic tier — used for chat, tool calling and background extraction."
  );
}

// ── 8 · Free for students ────────────────────────────────────────
pres.addSection({ title: "Built to last" });
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "Built to last" });
  s.addText("Built to stay free for students", { placeholder: "title" });
  txt(s, "Deterministic code does the ranking and fetching; the model only talks and extracts.", 0.7, 1.3, 11.9, 0.36, { fontSize: 14.5, color: C.muted });

  const cards = [
    { value: "0", label: "databases", body: "Markdown files and JSON snapshots. No auth, no queue, no vector store in v0." },
    { value: "1", label: "cheap model", body: "Gemini 3.5 Flash Lite for chat, routing output and background memory extraction." },
    { value: "¢", label: "per user per day", body: "Rules rank first; the model answers from top candidates and small context." },
    { value: "2", label: "public APIs", body: "GSoC archive and GitHub — no scraping and no paid data vendors." },
  ];
  cards.forEach((c, i) => {
    const x = 0.7 + i * (2.84 + 0.19);
    box(s, x, 1.9, 2.84, 2.72, C.white, { radius: 0.16, line: C.line, shadow: true });
    txt(s, c.value, x + 0.28, 2.14, 2.3, 0.68, { fontFace: FONT_HEAD, fontSize: 36, bold: true, color: C.blueDeep });
    txt(s, c.label, x + 0.28, 2.84, 2.3, 0.3, { fontSize: 13.5, bold: true, color: C.ink });
    txt(s, c.body, x + 0.28, 3.26, 2.3, 1.2, { fontSize: 12, color: C.muted, lineSpacingMultiple: 1.2 });
  });

  box(s, 0.7, 4.94, 11.93, 1.5, C.rail, { radius: 0.16 });
  txt(s, "What's deliberately out of v0", 1.05, 5.14, 6.0, 0.32, { fontFace: FONT_HEAD, fontSize: 17, bold: true, color: C.amber });
  txt(s, "No WhatsApp bot. No dashboards. No vector database. No recruiter flows. Ship the smallest loop that helps a student open their first PR.", 1.05, 5.52, 11.15, 0.7, {
    fontSize: 14, color: C.white, lineSpacingMultiple: 1.2,
  });

  txt(s, "Swap markdown memory for Postgres/pgvector when concurrency or scale demands it — the interface stays put.", 0.7, 6.6, 11.9, 0.3, { fontSize: 11.5, color: C.softMuted });
  s.addNotes(
    "Cost was a design constraint because this is free for students. There is no database in v0, a single cheap Flash-Lite model, and ranking is deterministic over JSON and markdown. The two external data sources are the public GSoC archive and the GitHub API. We also deliberately cut a lot — no WhatsApp, no dashboards, no vector DB — because the smallest useful loop is onboarding, org picks, tasks and a proposal plan."
  );
}

// ── 9 · What's next ──────────────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CONTENT_LIGHT", sectionTitle: "Built to last" });
  s.addText("Where it goes next", { placeholder: "title" });
  txt(s, "Memory and tools are the only seams — every next step adds onto them rather than rewriting.", 0.7, 1.3, 11.9, 0.36, { fontSize: 14.5, color: C.muted });

  const items = [
    { x: 0.7, y: 1.88, tag: "Memory", fill: C.blueSoft, color: C.blueDeep, title: "Deeper GitHub memory", body: "Pull events, authored and reviewed PRs, and contribution quality — not just counts." },
    { x: 6.78, y: 1.88, tag: "Capture", fill: C.amberSoft, color: C.amberDark, title: "Voice + meeting capture", body: "Speak a note after a session (Wispr-style) or paste call notes; auto-extract tasks." },
    { x: 0.7, y: 4.05, tag: "Ritual", fill: C.greenSoft, color: C.green, title: "Semantic recall + check-ins", body: "pgvector search over older notes; a daily “what next?” grounded in open tasks." },
    { x: 6.78, y: 4.05, tag: "Reach", fill: C.blueSoft, color: C.blueDeep, title: "More programs, same engine", body: "LFX, Summer of Bitcoin and C4GT as data over the same org and proposal tools." },
  ];
  for (const it of items) {
    box(s, it.x, it.y, 5.85, 1.98, C.white, { radius: 0.16, line: C.line, shadow: true });
    pill(s, it.tag, it.x + 0.3, it.y + 0.24, it.tag.length * 0.085 + 0.42, 0.28, it.fill, it.color, { fontSize: 10.5 });
    txt(s, it.title, it.x + 0.3, it.y + 0.66, 5.25, 0.36, { fontFace: FONT_HEAD, fontSize: 20, bold: true, color: C.ink });
    txt(s, it.body, it.x + 0.3, it.y + 1.1, 5.25, 0.7, { fontSize: 13.5, color: C.muted, lineSpacingMultiple: 1.18 });
  }
  txt(s, "Swap memory.py and tools.py to scale — the agents and UI don't change.", 0.7, 6.4, 11.9, 0.3, { fontSize: 12, color: C.muted, italic: true });
  s.addNotes(
    "Next steps are additive: enrich GitHub sync with events and reviewed PRs, add Wispr-style voice note capture on top of pasted notes, add semantic recall and daily check-ins once there are enough notes, and load more programs — LFX, Summer of Bitcoin, C4GT — as data over the same tools. Because everything routes through memory.py and tools.py, swapping markdown for Postgres and pgvector doesn't touch the agents."
  );
}

// ── 10 · Closing ─────────────────────────────────────────────────
{
  const s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Built to last" });
  s.addText("Start where you are.\nShip your first PR.", { placeholder: "title" });
  s.addText("oss-mentor — Mentor, Org Finder, Proposal Writer", { placeholder: "subtitle" });
  txt(s, "A persistent memory, three specialist agents, and live GSoC + GitHub data.", 0.8, 5.32, 9.5, 0.4, { fontSize: 15, color: C.softText });

  // branch-node motif
  s.addShape(S.line, { x: 11.35, y: 2.15, w: 0, h: 2.35, line: { color: C.navyLine, width: 1.5 } });
  const nodes = [
    { y: 2.0, color: C.amber },
    { y: 3.08, color: C.blue },
    { y: 4.16, color: C.periwinkle },
  ];
  for (const n of nodes) {
    s.addShape(S.ellipse, { x: 11.18, y: n.y, w: 0.34, h: 0.34, fill: { color: n.color }, line: { color: n.color, width: 0.25 } });
  }
  s.addNotes(
    "Close on the promise: oss-mentor meets a student where they are, remembers what they've done, and tells them the one next thing to do. The v0 is live and already handles org finding, alumni outreach, proposal planning, and persistent memory with pasted notes."
  );
}

// ── Write + theme ────────────────────────────────────────────────
(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
