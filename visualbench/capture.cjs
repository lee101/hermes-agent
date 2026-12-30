// Render the saved CLI comparison. No hosted app, live model or network.
const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const run = require("./results.json");
const task = run.task;
const escape = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

async function capture() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_BIN || undefined,
    args: ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--disable-extensions",
      "--disable-background-networking", "--no-first-run", "--disable-features=MediaRouter,DialMediaRouteProvider"]
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1120, height: 720 } });
    await page.route("**/*", route => route.abort());
    await page.setContent(`<!doctype html><meta charset="UTF-8"><style>
      *{box-sizing:border-box}body{margin:0;background:#0b1424;color:#eff6ff;font:17px Arial,sans-serif}
      main{margin:auto;padding:44px 5%;max-width:1200px}header,footer,.row{display:flex;justify-content:space-between;align-items:center;gap:12px}
      header{border-bottom:1px solid #30415f;padding-bottom:22px}h1{font-size:40px;margin:0;letter-spacing:-1.6px}
      small,b{color:#68e1c0;font: bold 13px monospace;letter-spacing:1.3px}p{line-height:1.5}
      h2{font-size:21px;letter-spacing:-.5px;margin:0 0 20px}section{display:grid;grid-template-columns:1.2fr 1fr;gap:20px;margin:26px 0}
      article{background:#131f35;border:1px solid #30415f;border-radius:16px;padding:26px;min-width:0}
      .row{border-top:1px solid #283956;padding:13px 0}code,pre{color:#bfd6fc;font:15px/1.55 monospace;white-space:pre-wrap;overflow-wrap:anywhere}
      pre{padding:15px 18px;background:#0b1424;border-radius:8px}strong{color:#ffe39b}footer{font-size:14px;color:#a8bbd6}
      @media(max-width:780px){main{padding:26px 16px}header,footer{flex-direction:column;align-items:flex-start}section{grid-template-columns:1fr}h1{font-size:33px}article{padding:18px}code{font-size:13px}}
    </style><main><header><h1>Jojo <span style="color:#68e1c0">/</span> Visualbench</h1>
    <small>LINUX x86-64 &nbsp; · &nbsp; OFFLINE REPLAY</small></header>
    <section><article><h2>One task, two entry points</h2><small>01 &nbsp; PROMPT</small>
    <p>${escape(task.question)}</p><small>02 &nbsp; READ_FILE</small>
    <pre>${escape(task.file.trim())}</pre><small>03 &nbsp; MATCHING RESPONSE</small>
    <p><strong>${escape(task.answer)}</strong></p>
    <code>${task.usage.api_calls} calls · ${task.usage.input_tokens} in / ${task.usage.output_tokens} out · exit ${task.exit}</code>
    </article><article><h2>Hermes vs Jojo</h2>
    ${run.commands.map(c => `<div class="row"><code>${escape(c.args.join(" "))}</code><b>EXIT ${c.exit} ✓</b></div>`).join("")}
    <p>Matched stdout, stderr and exit status.</p></article></section>
    <footer><span>Real CLI and file read. Scripted loopback model and token counts.</span>
    <b>${run.native.length} NATIVE CHECKS PASSED</b></footer></main>`);
    for (const [name, width] of [["desktop", 1120], ["mobile", 390]]) {
      await page.setViewportSize({ width, height: 680 });
      if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) throw Error("overflow");
      await page.screenshot({ path: path.join(__dirname, name + ".png"), fullPage: true });
    }
  } finally {
    await browser.close();
  }
}
capture().catch(err => { console.error(err); process.exitCode = 1; });
