import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн (Claude Opus 5.5) санал болгосон self-healing локатор.
// Эвдэрсэн #loginBtn-ийн оронд demo-v2.html-ийн DOM-оос: form.auth-form доторх submit товч.
// Энэ засвар нь зөвхөн v2-ын бүтцэд зориулагдсан тул хуудсыг v2-оор тогтмол заав.
test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button[type="submit"]');
  await expect(btn).toHaveText('Нэвтрэх');
  await btn.click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг + нэрээр хайна.
//   npx playwright test -g семантик
//   DEMO=demo-v2.html npx playwright test -g семантик
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
