// Poster template generator (landscape 48x36 in, or portrait 36x48 in).
// Usage: node src/pptx/poster.js <palette.json> <logo dir> <out.pptx> <landscape|portrait>
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const [palFile, logoDir, outFile, orient] = process.argv.slice(2);
const P = JSON.parse(fs.readFileSync(palFile, "utf8"));
const ID = P.colors.identity, NE = P.colors.neutral, T = P.type.poster;
const logo = (f) => path.join(logoDir, "png", f);

const land = orient !== "portrait";
const W = land ? 48 : 36, H = land ? 36 : 48;
const NCOL = land ? 3 : 2;
const M = 1.0, GAP = 1.0, HEAD = land ? 6.2 : 7.0, FOOT = 2.6;
const colW = (W - 2 * M - (NCOL - 1) * GAP) / NCOL;

const pres = new pptxgen();
pres.defineLayout({ name: "POSTER", width: W, height: H });
pres.layout = "POSTER";
pres.theme = { headFontFace: P.fonts.sans, bodyFontFace: P.fonts.sans };
pres.author = P.name;
pres.company = P.name;
pres.title = `${P.name} poster template (${W}x${H} in)`;
const C = pres.SchemeColor;
const ph = (options, text) => ({ placeholder: { options, text } });

const markH = HEAD - 2.0;
const qr = 4.0;
pres.defineSlideMaster({
  title: "Poster",
  background: { color: NE.white },
  objects: [
    { rect: { x: 0, y: 0, w: W, h: HEAD, fill: { color: ID.navy } } },
    { image: { path: logo("mark.png"), x: M, y: 1.0, w: markH, h: markH } },
    ph({ name: "title", type: "title", x: M + markH + 1.0, y: 0.7, w: W - 2 * M - markH - qr - 2.0, h: HEAD * 0.52,
      fontSize: T.title, bold: true, color: NE.white, align: "left", valign: "bottom", margin: 0 }, "Poster title: the main finding as a sentence"),
    ph({ name: "authors", type: "body", x: M + markH + 1.0, y: 0.75 + HEAD * 0.52, w: W - 2 * M - markH - qr - 2.0, h: 1.0,
      fontSize: T.authors, color: NE.white, valign: "top", margin: 0 }, "Henri F. Drake¹, Coauthor², Coauthor¹"),
    ph({ name: "affil", type: "body", x: M + markH + 1.0, y: 1.8 + HEAD * 0.52, w: W - 2 * M - markH - qr - 2.0, h: 0.8,
      fontSize: T.caption + 4, color: ID.teal_light, valign: "top", margin: 0 }, "¹University of California, Irvine  ²Other institution"),
    ph({ name: "qr", type: "pic", x: W - M - qr, y: (HEAD - qr) / 2, w: qr, h: qr }, "QR code"),
    ph({ name: "refs", type: "body", x: M, y: H - FOOT + 0.3, w: W * 0.55, h: FOOT - 0.6,
      fontSize: T.caption - 4, color: C.text2, valign: "top", margin: 0 }, "References and acknowledgments"),
    ph({ name: "funders", type: "pic", x: W * 0.55 + M + 1, y: H - FOOT + 0.3, w: W - (W * 0.55 + 2 * M + 1), h: FOOT - 0.6 }, "Funder logos"),
  ],
});

// Example content: section blocks per column
const sl = pres.addSlide({ masterName: "Poster" });
sl.addText("Poster title: the main finding as a sentence", { placeholder: "title" });
sl.addText([{ text: "Henri F. Drake", options: { bold: true } }, { text: "¹, Coauthor², Coauthor¹" }], { placeholder: "authors" });
sl.addText("¹Department of Earth System Science, University of California, Irvine  ²Other institution", { placeholder: "affil" });
sl.addText("References: Author et al. (2025), Journal. Funding: NSF, NASA. Contact: hfdrake@uci.edu", { placeholder: "refs" });

const top = HEAD + 1.0, bottom = H - FOOT - 0.4;
const sections = land
  ? [["1. Motivation", "2. Methods"], ["3. Result one", "4. Result two"], ["5. Result three", "Conclusions"]]
  : [["1. Motivation", "2. Methods", "3. Result one"], ["4. Result two", "5. Result three", "Conclusions"]];
sections.forEach((col, ci) => {
  const x = M + ci * (colW + GAP);
  const blockH = (bottom - top) / col.length;
  col.forEach((head, si) => {
    const y = top + si * blockH;
    const concl = head === "Conclusions";
    if (concl) sl.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x - 0.3, y: y - 0.3, w: colW + 0.6, h: blockH - 0.4,
      fill: { color: NE.bg_soft }, line: { color: NE.bg_soft }, rectRadius: 0.4, objectName: "Conclusions panel" });
    sl.addText(head, { x, y, w: colW, h: 1.0, fontSize: T.heading, bold: true, color: concl ? ID.navy : ID.teal,
      margin: 0, valign: "top", isTextBox: true, objectName: `${head} heading` });
    sl.addText(concl
      ? [{ text: "First take-home point", options: { bullet: { type: "number" }, breakLine: true, paraSpaceAfter: 10 } },
         { text: "Second take-home point", options: { bullet: { type: "number" }, breakLine: true, paraSpaceAfter: 10 } },
         { text: "Third take-home point", options: { bullet: { type: "number" } } }]
      : [{ text: "Two or three sentences. Colored words mark processes: " }, { text: "warming", options: { color: P.colors.science.warm, bold: true } },
         { text: ", " }, { text: "cooling", options: { color: P.colors.science.cold, bold: true } }, { text: ", " },
         { text: "mixing", options: { color: P.colors.science.mix, bold: true } }, { text: "." }],
      { x, y: y + 1.25, w: colW, h: concl ? blockH - 2.2 : 1.6, fontSize: T.body, color: NE.ink, margin: 0, valign: "top",
        isTextBox: true, objectName: `${head} text` });
    if (!concl) {
      const fy = y + 3.0, fh = blockH - 3.6;
      sl.addShape(pres.shapes.RECTANGLE, { x, y: fy, w: colW, h: fh, fill: { color: NE.bg_soft }, line: { color: NE.line, width: 1.5, dashType: "dash" },
        objectName: `${head} figure` });
      sl.addText(`Figure (${colW.toFixed(1)} in wide); replace this box`, { x, y: fy + fh / 2 - 0.5, w: colW, h: 1.0, fontSize: T.caption,
        color: NE.muted, align: "center", isTextBox: true, objectName: `${head} figure label` });
    }
  });
});

pres.writeFile({ fileName: outFile }).then(() => console.log("wrote", outFile));
