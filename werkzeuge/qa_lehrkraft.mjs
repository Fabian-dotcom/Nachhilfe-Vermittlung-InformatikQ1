export default async function run(page, ui) {
  // Lehrkraft-Login
  await page.goto("http://127.0.0.1:5000/login");
  await page.fill("#benutzername", "akrueger");
  await page.fill("#passwort", "krueger");
  await page.click("button[type=submit]");
  await page.waitForURL("**/dashboard");
  await page.screenshot({
    path: "werkzeuge/screenshot_lehrkraft.png",
    fullPage: true,
  });
  return "ok";
}
