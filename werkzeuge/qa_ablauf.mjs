export default async function run(page, ui) {
  const ergebnis = {};

  // 1. Login als Schueler lmueller (Passwort = Nachname klein)
  await page.goto("http://127.0.0.1:5000/login");
  await page.fill("#benutzername", "lmueller");
  await page.fill("#passwort", "mueller");
  await page.click("button[type=submit]");
  await page.waitForURL("**/dashboard");
  ergebnis.dashboard = (await page.textContent("body")).includes(
    "Mein Suchprofil",
  );

  // 2. Suche starten
  await page.click('form[action="/suche"] button');
  await page.waitForLoadState("networkidle");
  ergebnis.suchmeldung =
    (await page.textContent("body")).match(/Suche erfolgreich[^<]*/)?.[0] ||
    "keine Meldung";

  // 3. Vermittlungsgebuehr bezahlen
  await page.click('form[action="/zahlung-vermittlung"] button');
  await page.waitForLoadState("networkidle");
  ergebnis.zahlung = (await page.textContent("body")).includes(
    "Zahlungseingang",
  );

  // 4. Ergebnisliste anzeigen
  await page.goto("http://127.0.0.1:5000/ergebnisliste");
  ergebnis.liste =
    (await page.textContent("body")).match(/Anna Krueger/)?.[0] ||
    "nicht gefunden";

  // 5. Lehrkraft-Login und Registrierungsgebuehr bezahlen
  await page.goto("http://127.0.0.1:5000/logout");
  await page.goto("http://127.0.0.1:5000/login");
  await page.fill("#benutzername", "mfisher");
  await page.fill("#passwort", "fisher");
  await page.click("button[type=submit]");
  await page.waitForURL("**/dashboard");
  ergebnis.lehrkraftDashboard = (await page.textContent("body")).includes(
    "Registrierungsgeb",
  );

  await page.click('form[action="/zahlung-registrierung"] button');
  await page.waitForLoadState("networkidle");
  ergebnis.lehrkraftAktiv = (await page.textContent("body")).includes(
    "Angebote sind sichtbar",
  );

  // 6. Angebotsprofil hinzufuegen
  await page.fill("#fach", "Physik");
  await page.fill("#klassenstufen", "9, 10");
  await page.fill("#schultypen", "Gymnasium");
  await page.fill("#honorarVon", "20");
  await page.fill("#honorarBis", "30");
  await page.click('form[action="/angebot-hinzufuegen"] button');
  await page.waitForLoadState("networkidle");
  ergebnis.neuesAngebot = (await page.textContent("body")).includes("Physik");

  return ergebnis;
}
