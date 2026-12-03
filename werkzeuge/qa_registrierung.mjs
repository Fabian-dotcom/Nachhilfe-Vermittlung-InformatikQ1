export default async function run(page, ui) {
  // Rolle waehlen und Formular abschicken (neuer Nutzer)
  await page.goto("http://127.0.0.1:5000/registrierung");
  await page.click('.rolle-karte[data-rolle="schueler"]');
  await page.fill("#benutzername", "nfischer");
  await page.fill("#passwort", "fischer");
  await page.fill("#vorname", "Nico");
  await page.fill("#name", "Fischer");
  await page.fill("#geburtsdatum", "2009-07-07");
  await page.fill("#strasse", "Seestrasse");
  await page.fill("#hausnummer", "5");
  await page.fill("#plz", "20095");
  await page.fill("#ort", "Hamburg");
  await page.fill("#telefonnummer", "040 123456");
  await page.fill("#email", "nico.fischer@test.de");
  await page.fill("#klassenstufe", "8");
  await page.fill("#schulname", "Gymnasium Osterfeld");
  await page.fill("#faecher", "Mathematik");
  await page.fill("#preisVon", "10");
  await page.fill("#preisBis", "22");
  await page.click("button[type=submit]");
  await page.waitForLoadState("networkidle");
  const text = await page.textContent("body");
  return {
    erfolg: text.includes("Registrierung erfolgreich"),
    loginSeite: text.includes("Anmelden"),
  };
}
