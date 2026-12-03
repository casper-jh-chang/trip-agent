// Usage: edit SPACE_ID / QUESTION, then: ego-browser nodejs < diandian_ask.mjs
// Asks Xiaohongshu 点点 in a NEW conversation (never in the user's existing chats) and prints the answer text.
// The entry point and button labels change between versions: if a step fails, follow
// skills/trip-browser/references/diandian_ask.md by hand. Never trust addresses in the answer.
const SPACE_ID = null;
const QUESTION = "<城市><片区>的<品类>，本地人常去的，请排除商家投放、探店广告和评论区翻车的店，给出店名和推荐理由";   // REQUIRED: replace every <...>
if (/[<>]/.test(QUESTION)) throw new Error("Edit QUESTION first: fill in this trip's city, area and category");

const entry = SPACE_ID === null ? undefined : (await listTaskSpaces()).find(s => s.id === SPACE_ID);
const task = !entry ? await taskSpace("trip-agent research") : entry.ownership === "agentDelegatedToUser" ? await takeOverTaskSpace(SPACE_ID) : await taskSpace(SPACE_ID);
const page = (await task.pages())[0] ?? (await task.adopt((await task.tabs())[0].page));
await page.goto("https://www.xiaohongshu.com/explore", { timeout: 30000 });
await page.waitForTimeout(2500);
console.log(await page.snapshot());   // locate the 点点 entry and the "新对话" button in this snapshot
// Next round (with refs from the snapshot):
//   await page.click("<点点 entry>"); await page.click("text=新对话");
//   confirm the conversation area is empty, then:
//   await page.fill("<input>", QUESTION); await page.press("<input>", "Enter");
//   await page.waitForTimeout(15000); console.log(await page.evaluate(() => document.body.innerText.slice(-4000)));
