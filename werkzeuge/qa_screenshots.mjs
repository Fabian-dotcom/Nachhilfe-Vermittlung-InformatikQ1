export default async function run(page, ui) {
  // Login als Schueler
  await page.goto("http://127.0.0.1:5000/login");
  await page.fill("#benutzername", "lmueller");
  await page.fill("#passwort", "mueller");
  await page.click("button[type=submit]");
  await page.waitForURL("**/dashboard");

  // Suche starten (Meldung + Zahlbutton erscheinen)
  await page.click('form[action="/suche"] button');
  await page.waitForLoadState("networkidle");
  await page.screenshot({
    path: "werkzeuge/screenshot_dashboard_suche.png",
    fullPage: true,
  });

  // Bezahlen und Ergebnisliste ansehen
  await page.click('form[action="/zahlung-vermittlung"] button');
  await page.waitForLoadState("networkidle");
  await page.goto("http://127.0.0.1:5000/ergebnisliste");
  await page.screenshot({
    path: "werkzeuge/screenshot_ergebnisliste.png",
    fullPage: true,
  });

  // Lehrkraft-Dashboard
  await page.goto("http://127.0.0.1:5000/logout");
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
