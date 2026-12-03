// Usage: edit SPACE_ID / KEYWORD, then: ego-browser nodejs < xhs_search.mjs
// Searches Xiaohongshu and prints note cards (title, link, likes). Read-only: never like/comment/follow.
const SPACE_ID = null;
const KEYWORD = "<城市> <片区> <品类> 本地人";   // REQUIRED: replace every <...> with this trip's words
if (/[<>]/.test(KEYWORD)) throw new Error("Edit KEYWORD first: 城市 + 片区 + 品类 + 意图, e.g. city, area, '小酒馆', '本地人'");

const entry = SPACE_ID === null ? undefined : (await listTaskSpaces()).find(s => s.id === SPACE_ID);
const task = !entry ? await taskSpace("trip-agent research") : entry.ownership === "agentDelegatedToUser" ? await takeOverTaskSpace(SPACE_ID) : await taskSpace(SPACE_ID);
const page = (await task.pages())[0] ?? (await task.adopt((await task.tabs())[0].page));
await page.goto("https://www.xiaohongshu.com/search_result?keyword=" + encodeURIComponent(KEYWORD), { timeout: 30000 });
await page.waitForTimeout(3500);
const cards = await page.evaluate(() => [...document.querySelectorAll("section, .note-item")].map(s => {
  const a = s.querySelector("a[href*='/explore/'], a[href*='/search_result/']");
  return a ? { title: (s.innerText || "").split("\n")[0].slice(0, 60), href: a.href, text: (s.innerText || "").replace(/\s+/g, " ").slice(0, 120) } : null;
}).filter(Boolean).slice(0, 30));
const loginWall = /登录后查看|扫码登录/.test(await page.evaluate(() => document.body.innerText.slice(0, 800)));
console.log({ taskSpaceId: task.spaceId, keyword: KEYWORD, loginWall, n: cards.length });
if (loginWall) { await task.handOff(); console.log("HANDED OFF for login"); }
else console.log(JSON.stringify(cards, null, 1));
