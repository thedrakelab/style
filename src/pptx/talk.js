// Talk template generator. Run via `python src/build.py` (which writes build/palette.json first).
// Usage: node src/pptx/talk.js <palette.json> <logo dir> <out.pptx>
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const [palFile, logoDir, outFile] = process.argv.slice(2);
const P = JSON.parse(fs.readFileSync(palFile, "utf8"));
const ID = P.colors.identity, NE = P.colors.neutral, SC = P.colors.science, T = P.type.slides;
const logo = (f) => path.join(logoDir, "png", f);

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: P.fonts.sans, bodyFontFace: P.fonts.sans };
pres.author = P.name;
pres.company = P.name;
pres.title = `${P.name} talk template`;
const C = pres.SchemeColor;

const W = 13.333, M = 0.5, CW = W - 2 * M;
const ph = (options, text) => ({ placeholder: { options, text } });
const TITLE = (o = {}) => ph({ name: "title", type: "title", x: M, y: 0.3, w: CW, h: 0.9,
  fontSize: T.title, color: C.text1, valign: "top", align: "left", margin: 0, ...o }, "Slide title");
const CITE = (color = C.text2) => ph({ name: "citation", type: "body", x: M, y: 6.95, w: 11.0, h: 0.36,
  fontSize: T.caption, color, valign: "bottom", margin: 0 }, "Author, Drake, Author (Year), Journal. DOI (delete if unused)");
const TAKEAWAY = (color = C.text1) => ph({ name: "takeaway", type: "body", x: M, y: 6.45, w: 11.0, h: 0.45,
  fontSize: 18, bold: true, color, valign: "bottom", margin: 0 }, "Optional one-line takeaway (delete if unused)");
const FIG_TOP = 1.3, FIG_H = 5.05; // figure area leaves room for takeaway + citation

const layout = (title, objects, bg = NE.white) =>
  pres.defineSlideMaster({ title, background: { color: bg }, objects });

// ---------- Layouts ----------
layout("Talk Title", [
  { image: { path: logo("horizontal.png"), x: M, y: 0.45, w: 3.9, h: 3.9 / P.logo.horizontal_aspect } },
  ph({ name: "title", type: "title", x: 1, y: 1.6, w: W - 2, h: 1.9, fontSize: 38, color: C.text1, align: "center", valign: "bottom" }, "Talk title: a clear, specific claim"),
  ph({ name: "authors", type: "body", x: 1, y: 3.7, w: W - 2, h: 0.55, fontSize: 22, color: C.text1, align: "center", valign: "top" }, "Henri F. Drake, Coauthor, Coauthor"),
  ph({ name: "affil", type: "body", x: 1, y: 4.25, w: W - 2, h: 0.5, fontSize: 16, color: C.text2, align: "center", valign: "top" }, "Department of Earth System Science, University of California, Irvine"),
  ph({ name: "venue", type: "body", x: 1, y: 4.75, w: W - 2, h: 0.45, fontSize: 16, color: C.accent6, align: "center", valign: "top", italic: true }, "Venue · Date"),
  ph({ name: "logos", type: "pic", x: 3.67, y: 5.6, w: 6, h: 1.3 }, "Funding / institution logos"),
]);

layout("Talk Title (Dark)", [
  { image: { path: logo("horizontal-white.png"), x: M, y: 0.45, w: 3.9, h: 3.9 / P.logo.horizontal_aspect } },
  ph({ name: "title", type: "title", x: 1, y: 1.6, w: W - 2, h: 1.9, fontSize: 38, color: NE.white, align: "center", valign: "bottom" }, "Talk title: a clear, specific claim"),
  ph({ name: "authors", type: "body", x: 1, y: 3.7, w: W - 2, h: 0.55, fontSize: 22, color: NE.white, align: "center", valign: "top" }, "Henri F. Drake, Coauthor, Coauthor"),
  ph({ name: "affil", type: "body", x: 1, y: 4.25, w: W - 2, h: 0.5, fontSize: 16, color: ID.teal_light, align: "center", valign: "top" }, "Department of Earth System Science, University of California, Irvine"),
  ph({ name: "venue", type: "body", x: 1, y: 4.75, w: W - 2, h: 0.45, fontSize: 16, color: ID.gold, align: "center", valign: "top", italic: true }, "Venue · Date"),
], ID.navy);

layout("Outline", [
  TITLE(),
  ph({ name: "body", type: "body", x: M, y: 1.5, w: CW, h: 5.3, fontSize: 24, color: C.text1, valign: "top" }, "Section titles (bold the current one)"),
]);

layout("Section Divider", [
  ph({ name: "label", type: "body", x: 1, y: 2.6, w: 11.33, h: 0.5, fontSize: 18, color: C.accent5, bold: true, valign: "bottom", margin: 0 }, "Part 1"),
  ph({ name: "title", type: "title", x: 1, y: 3.15, w: 11.33, h: 1.6, fontSize: 40, color: C.text1, align: "left", valign: "top", margin: 0 }, "Section title"),
], NE.bg_soft);

layout("Title + Text", [
  TITLE(),
  ph({ name: "body", type: "body", x: M, y: 1.4, w: CW, h: 5.0, fontSize: T.body, color: C.text1, valign: "top" }, "Text"),
  TAKEAWAY(), CITE(),
]);

layout("Title + Figure", [
  TITLE(),
  ph({ name: "figure", type: "pic", x: M, y: FIG_TOP, w: CW, h: FIG_H }, "Figure"),
  TAKEAWAY(), CITE(),
]);

layout("Figure + Annotations", [
  TITLE(),
  ph({ name: "figure", type: "pic", x: M, y: FIG_TOP, w: 8.4, h: FIG_H }, "Figure"),
  ph({ name: "notes", type: "body", x: 9.2, y: FIG_TOP, w: 3.63, h: FIG_H, fontSize: 18, color: C.text1, valign: "middle" }, "Short colored labels or takeaways"),
  TAKEAWAY(), CITE(),
]);

layout("Text + Figure", [
  TITLE(),
  ph({ name: "body", type: "body", x: M, y: 1.4, w: 4.7, h: 4.95, fontSize: T.body, color: C.text1, valign: "top" }, "Text"),
  ph({ name: "figure", type: "pic", x: 5.5, y: FIG_TOP, w: 7.33, h: FIG_H }, "Figure"),
  TAKEAWAY(), CITE(),
]);

layout("Two Figures", [
  TITLE(),
  ph({ name: "capL", type: "body", x: M, y: 1.3, w: 6.0, h: 0.45, fontSize: 18, color: C.text1, align: "center", valign: "bottom" }, "Left panel label"),
  ph({ name: "capR", type: "body", x: 6.83, y: 1.3, w: 6.0, h: 0.45, fontSize: 18, color: C.text1, align: "center", valign: "bottom" }, "Right panel label"),
  ph({ name: "figL", type: "pic", x: M, y: 1.85, w: 6.0, h: 4.5 }, "Figure"),
  ph({ name: "figR", type: "pic", x: 6.83, y: 1.85, w: 6.0, h: 4.5 }, "Figure"),
  TAKEAWAY(), CITE(),
]);

layout("Figure (Dark)", [
  TITLE({ fontSize: 24, color: NE.white }),
  ph({ name: "figure", type: "pic", x: M, y: 1.0, w: CW, h: 5.85 }, "Figure or movie"),
  CITE("A6A6A6"),
], NE.black);

layout("Key Message", [
  TITLE(),
  ph({ name: "body", type: "body", x: 1.0, y: 1.6, w: 11.33, h: 4.8, fontSize: 28, color: C.text1, valign: "middle" }, "One or two sentences the audience should remember"),
]);

layout("Equation", [
  TITLE(),
  ph({ name: "eq", type: "body", x: 1.0, y: 1.6, w: 11.33, h: 2.4, fontSize: 32, color: C.text1, align: "center", valign: "middle" }, "Equation (Insert ▸ Equation)"),
  ph({ name: "body", type: "body", x: 1.0, y: 4.25, w: 11.33, h: 2.2, fontSize: T.body, color: C.text1, valign: "top" }, "What each term means; color terms to match the equation"),
  CITE(),
]);

layout("Paper", [
  TITLE(),
  ph({ name: "paper", type: "pic", x: M, y: 1.3, w: 4.3, h: 5.55 }, "Screenshot of first page"),
  ph({ name: "body", type: "body", x: 5.2, y: 1.4, w: 4.9, h: 5.4, fontSize: T.body, color: C.text1, valign: "top" }, "Citation and one-paragraph summary"),
  ph({ name: "qr", type: "pic", x: 10.43, y: 1.4, w: 2.4, h: 2.4 }, "QR code"),
]);

layout("Title Only", [TITLE(), CITE()]);

layout("Summary", [
  TITLE(),
  ph({ name: "body", type: "body", x: M, y: 1.4, w: 7.6, h: 5.4, fontSize: 22, color: C.text1, valign: "top" }, "Numbered take-home points"),
  ph({ name: "figure", type: "pic", x: 8.4, y: 1.4, w: 4.43, h: 5.4 }, "Summary schematic"),
]);

// Acknowledgments: 2 rows x 5 people + funder strip
const ackObjs = [TITLE()];
for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) {
  const x = 0.9 + c * 2.4, y = 1.35 + r * 2.35, i = r * 5 + c + 1;
  ackObjs.push(ph({ name: `photo${i}`, type: "pic", x, y, w: 1.5, h: 1.5 }, "Photo"));
  ackObjs.push(ph({ name: `name${i}`, type: "body", x: x - 0.35, y: y + 1.55, w: 2.2, h: 0.55, fontSize: 13, color: C.text1, align: "center", valign: "top", margin: 0 }, "Name, role"));
}
ackObjs.push(ph({ name: "funders", type: "pic", x: 1.67, y: 6.0, w: 10, h: 1.0 }, "Funder logos (one pre-arranged image)"));
layout("Acknowledgments", ackObjs);

layout("Questions", [
  { image: { path: logo("mark.png"), x: 9.0, y: 1.9, w: 3.2, h: 3.2 } },
  ph({ name: "title", type: "title", x: 1, y: 1.6, w: 7.2, h: 1.3, fontSize: 44, color: NE.white, align: "left", valign: "bottom", margin: 0 }, "Thank you!"),
  ph({ name: "body", type: "body", x: 1, y: 3.1, w: 7.2, h: 3.0, fontSize: 18, color: ID.teal_light, valign: "top", margin: 0 }, "Contact, website, code links"),
], ID.navy);

layout("Backup Divider", [
  ph({ name: "label", type: "body", x: 1, y: 2.6, w: 11.33, h: 0.5, fontSize: 18, color: C.text2, bold: true, valign: "bottom", margin: 0 }, "Backup slides"),
  ph({ name: "title", type: "title", x: 1, y: 3.15, w: 11.33, h: 1.6, fontSize: 40, color: C.text2, align: "left", valign: "top", margin: 0 }, "Extra material for questions"),
], NE.bg_soft);

layout("Blank", []);

// ---------- Example slides ----------
const run = (text, o = {}) => ({ text, options: o });
const s = (masterName, sectionTitle) => pres.addSlide({ masterName, sectionTitle });
const num = (i, n, o = {}) => run(i, { bullet: { type: "number" }, breakLine: !!n, paraSpaceAfter: 12, ...o });

pres.addSection({ title: "Opening" });
let sl = s("Talk Title", "Opening");
sl.addText("Talk title: a clear, specific claim about the ocean", { placeholder: "title" });
sl.addText([run("Henri F. Drake", { bold: true }), run(", Coauthor One, Coauthor Two")], { placeholder: "authors" });
sl.addText("Department of Earth System Science, University of California, Irvine", { placeholder: "affil" });
sl.addText("Seminar or conference name · Month DD, YYYY", { placeholder: "venue" });
sl.addNotes("Logo strip: insert one pre-arranged PNG of funder/institution logos into the picture box.");

sl = s("Talk Title (Dark)", "Opening");
sl.addText("Alternative dark title slide (keep one of the two)", { placeholder: "title" });
sl.addText([run("Henri F. Drake", { bold: true }), run(", Coauthor One, Coauthor Two")], { placeholder: "authors" });
sl.addText("Department of Earth System Science, University of California, Irvine", { placeholder: "affil" });
sl.addText("Seminar or conference name · Month DD, YYYY", { placeholder: "venue" });

sl = s("Key Message", "Opening");
sl.addText("Main idea", { placeholder: "title" });
sl.addText([
  run("The usual question: how "), run("hot", { color: C.accent1, bold: true }), run(" is the water?", { breakLine: true }),
  run(" ", { breakLine: true }),
  run("Our question: how "), run("much", { color: C.accent3, bold: true }), run(" water is "), run("hot", { color: C.accent1, bold: true }), run(", and why?"),
], { placeholder: "body" });

sl = s("Outline", "Opening");
sl.addText("Outline", { placeholder: "title" });
sl.addText([num("First section", 1, { bold: true }), num("Second section", 1, { color: C.text2 }), num("Third section", 0, { color: C.text2 })], { placeholder: "body" });

pres.addSection({ title: "Results" });
sl = s("Section Divider", "Results");
sl.addText("Part 1", { placeholder: "label" });
sl.addText("First section title", { placeholder: "title" });

sl = s("Title + Figure", "Results");
sl.addText("Figure-led slide: the title states what the figure shows", { placeholder: "title" });
sl.addText([run("Insight: ", { color: C.accent1 }), run("the one thing to notice in this figure")], { placeholder: "takeaway" });
sl.addText([run("Author, "), run("Drake", { bold: true }), run(", Author (2025), "), run("GRL", { italic: true }), run(". DOI: 10.xxxx/xxxxx")], { placeholder: "citation" });

sl = s("Figure + Annotations", "Results");
sl.addText("Figure with process labels in the lab's science colors", { placeholder: "title" });
sl.addText([
  run("Warming / heat flux", { color: C.accent1, breakLine: true, paraSpaceAfter: 14 }),
  run("Cooling / advection", { color: C.accent2, breakLine: true, paraSpaceAfter: 14 }),
  run("Mixing", { color: C.accent3 }),
], { placeholder: "notes" });

sl = s("Text + Figure", "Results");
sl.addText("Model configuration", { placeholder: "title" });
sl.addText([
  run("Idealized MOM6 channel, 2 km resolution", { bullet: true, breakLine: true, paraSpaceAfter: 10 }),
  run("Coupled sea ice and ice shelf", { bullet: true, breakLine: true, paraSpaceAfter: 10 }),
  run("One experimental knob: katabatic wind speed", { bullet: true }),
], { placeholder: "body" });

sl = s("Two Figures", "Results");
sl.addText("Side-by-side comparison", { placeholder: "title" });
sl.addText("Control", { placeholder: "capL" });
sl.addText("Perturbed", { placeholder: "capR" });

sl = s("Equation", "Results");
sl.addText("Linearized planetary energy balance", { placeholder: "title" });
sl.addText("C dT′/dt = F(t) − λ T′", { placeholder: "eq" });
sl.addText([
  run("F(t)", { color: C.accent1, bold: true }), run(": radiative forcing", { breakLine: true, paraSpaceAfter: 8 }),
  run("λ", { color: C.accent2, bold: true }), run(": climate feedback parameter"),
], { placeholder: "body" });
sl.addNotes("Replace the placeholder text with a native equation (Insert > Equation, LaTeX mode).");

sl = s("Figure (Dark)", "Results");
sl.addText("Dark-background figure or animation", { placeholder: "title" });

sl = s("Paper", "Results");
sl.addText("New paper", { placeholder: "title" });
sl.addText([
  run("Author, ", {}), run("Drake", { bold: true }), run(" (2026). Title of the paper. ", {}), run("Journal", { italic: true, breakLine: true }),
  run(" ", { breakLine: true }),
  run("One-paragraph summary of what the paper shows and why it matters."),
], { placeholder: "body" });

pres.addSection({ title: "Closing" });
sl = s("Summary", "Closing");
sl.addText("Summary", { placeholder: "title" });
sl.addText([num("First take-home point", 1), num("Second take-home point", 1), num("Third take-home point", 0)], { placeholder: "body" });

sl = s("Acknowledgments", "Closing");
sl.addText("Acknowledgments", { placeholder: "title" });

sl = s("Questions", "Closing");
sl.addText("Thank you!", { placeholder: "title" });
sl.addText([
  run("Henri F. Drake", { bold: true, color: NE.white, breakLine: true }),
  run("hfdrake@uci.edu", { breakLine: true }),
  run("thedrakelab.github.io", { hyperlink: { url: P.website } }),
], { placeholder: "body" });

pres.addSection({ title: "Backup" });
sl = s("Backup Divider", "Backup");
sl.addText("Backup slides", { placeholder: "label" });
sl.addText("Extra material for questions", { placeholder: "title" });

pres.writeFile({ fileName: outFile }).then(() => console.log("wrote", outFile));
