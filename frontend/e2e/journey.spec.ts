import { expect, test } from '@playwright/test';
import origins from './origins.json';

test('private sign-in to Worker notes and a citation back to the submitted video', async ({ page, request }) => {
  const api = origins.apiOrigin + '/api/v1';
  const bridge = origins.appOrigin + '/api/v1';
  const unexpected: string[] = [];
  expect((await request.get(bridge + '/videos')).status()).toBe(401);
  expect((await request.get(bridge + '/health')).status()).toBe(404);
  await page.context().route('**/*', route => {
    const url = new URL(route.request().url());
    if (![origins.appOrigin, origins.apiOrigin].includes(url.origin)) {
      unexpected.push(url.origin);
      return route.abort();
    }
    return route.continue();
  });
  expect((await request.get(api + '/videos')).status()).toBe(401);
  await page.goto('/dashboard');
  await expect(page).toHaveURL(origins.appOrigin + '/auth');
  await expect(page.getByText('预发布仅限受邀账号登录。')).toBeVisible();
  await expect(page.getByRole('button', { name: '注册' })).toHaveCount(0);
  const outsider = await request.post(origins.apiOrigin + '/auth/v1/token', {
    data: { email: 'outsider@example.invalid', password: 'fixture-only' },
  });
  expect(outsider.ok()).toBeTruthy();
  const denied = await request.get(bridge + '/videos', {
    headers: { Authorization: 'Bearer ' + (await outsider.json()).access_token },
  });
  expect(denied.status()).toBe(403);
  await page.locator('input[type=email]').fill('reader@example.invalid');
  await page.locator('input[type=password]').fill('fixture-only');
  await page.getByRole('button', { name: '进入我的记忆空间' }).click();
  await expect(page).toHaveURL(origins.appOrigin + '/dashboard');

  await page.goto('/settings');
  await page.getByLabel('模型 API Key').fill('synthetic-browser-only');
  await page.getByRole('button', { name: '保存设置' }).click();
  await expect(page.getByText('设置已保存', { exact: true })).toBeVisible();

  await page.goto('/dashboard');
  await page.getByPlaceholder('粘贴 Bilibili 或抖音视频链接').fill('https://www.bilibili.com/video/BV1example');
  await page.getByPlaceholder('标题，可选', { exact: true }).fill('实验课');
  await page.getByRole('button', { name: '添加到我的记忆' }).click();
  await page.waitForURL('**/videos/*');
  const path = new URL(page.url()).pathname;
  const note = page.locator('pre').filter({ hasText: '实验记录采用 M731 编号' });
  await expect(note).toHaveCount(0);
  let reloads = 0;
  page.on('request', req => { if (req.isNavigationRequest() && req.frame() === page.mainFrame()) reloads++; });
  const finished = page.waitForResponse(async res =>
    res.url() === bridge + path + '/task' && res.ok() && (await res.json())?.status === 'succeeded',
  { timeout: 25000 });
  page.once('dialog', dialog => dialog.dismiss());
  await page.getByRole('button', { name: '一键处理并入库' }).click();
  await expect(page.getByText('已取消，未发送模型请求。')).toBeVisible();
  page.on('dialog', dialog => dialog.accept());
  const queued = page.waitForResponse(bridge + path + '/run');
  await page.getByRole('button', { name: '一键处理并入库' }).click();
  const response = await queued;
  expect(response.status()).toBe(202);
  const job = await response.json();
  expect(job.status).toBe('queued');
  expect(await (await finished).json()).toMatchObject({ id: job.task_id, video_id: job.id, attempts: 1 });
  await expect(note).toBeVisible();
  expect(reloads).toBe(0);

  await page.goto('/chat');
  await page.getByRole('textbox').fill('实验的校验编号是什么？');
  const answer = page.waitForResponse(bridge + '/chat');
  await page.getByRole('button', { name: '询问记忆' }).click();
  const result = await (await answer).json();
  expect(result.answer).toContain('M731 [1]');
  expect(result.sources.map((s: { video_id: string }) => s.video_id)).toEqual([job.id]);
  const citation = page.locator('a[aria-label^="[1] "]');
  await expect(citation).toHaveAttribute('href', path);
  await citation.click();
  await expect(page).toHaveURL(origins.appOrigin + path);
  await expect(note).toBeVisible();

  const login = await request.post(origins.apiOrigin + '/auth/v1/token', {
    data: { email: 'other@example.invalid', password: 'fixture-only' },
  });
  const headers = { Authorization: 'Bearer ' + (await login.json()).access_token };
  expect((await request.get(bridge + path, { headers })).status()).toBe(404);
  const sameOrigin = { ...headers, Origin: origins.appOrigin };
  const noConfirmation = await request.post(bridge + '/chat', { headers: sameOrigin, data: { question: 'test' } });
  expect(noConfirmation.status()).toBe(403);
  expect((await request.put(bridge + '/settings/ai', {
    headers: { ...headers, Origin: 'https://example.invalid' }, data: {},
  })).status()).toBe(403);
  const invalidUpload = await request.post(bridge + '/videos/upload', {
    headers: sameOrigin, multipart: { file: { name: 'invalid.txt', mimeType: 'text/plain', buffer: Buffer.from('test') } },
  });
  expect(invalidUpload.status()).toBe(415);
  expect((await request.get(api + path + '/task', { headers })).status()).toBe(404);
  const other = await request.post(api + '/chat', { headers, data: { question: '实验的校验编号是什么？' } });
  expect((await other.json()).sources).toEqual([]);
  expect(unexpected).toEqual([]);
});
