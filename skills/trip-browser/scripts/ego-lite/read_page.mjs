// Usage: edit SPACE_ID / URL / MAX below, then: ego-browser nodejs < read_page.mjs
// Opens a page in the trip's task space and prints its title + visible text (for the model to read).
const SPACE_ID = null;            // reuse the id printed by the first run; null = new space
const URL = "https://www.dianping.com/";
const MAX = 6000;

const entry = SPACE_ID === null ? undefined : (await listTaskSpaces()).find(s => s.id === SPACE_ID);
const task = !entry ? await taskSpace("trip-agent research")
  : entry.ownership === "user" ? await claimTaskSpace(SPACE_ID)
  : entry.ownership === "agentDelegatedToUser" ? await takeOverTaskSpace(SPACE_ID)
  : await taskSpace(SPACE_ID);
const page = (await task.pages())[0] ?? (await task.adopt((await task.tabs())[0].page));
await page.goto(URL, { timeout: 30000 });
await page.waitForTimeout(2500);
const text = await page.evaluate(() => document.body.innerText);
const needsUser = /登录|扫码|验证|安全验证|滑块|captcha/i.test(text.slice(0, 600));
console.log({ taskSpaceId: task.spaceId, url: await page.url(), title: await page.title(), needsUser });
if (needsUser) {
  await task.handOff();            // let the user log in / verify; resume after they say "继续"
  console.log("HANDED OFF: ask the user to log in or verify in Ego Lite, then resume with takeOverTaskSpace(id).");
} else {
  console.log(text.slice(0, MAX));
}
