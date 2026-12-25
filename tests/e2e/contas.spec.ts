import AxeBuilder from "@axe-core/playwright";
import { expect, test, type BrowserContext, type Page } from "@playwright/test";

/** Contas (superadmin) e observabilidade. No modo dev, o cookie `bf-dev-conta` escolhe quem está conectado; sem ele, é um administrador comum. */
const entrarComo = (c: BrowserContext, conta: "ti" | "dono" | "comum" | "ninguem") => c.addCookies([{ name: "bf-dev-conta", value: conta, url: "http://localhost:3120" }]);
const acessivel = async (page: Page, onde: string) => {
  const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const v = r.violations.map((x) => `${onde}: ${x.id} (${x.impact}): ${x.nodes.length}× ${x.nodes[0]?.target?.join(" ")}`);
  expect(v, v.join("\n")).toEqual([]);
};
const semRolagemLateral = async (page: Page) => expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(0);
const conta = (page: Page, email: string) => page.getByRole("list", { name: "Contas" }).getByRole("listitem").filter({ hasText: email });

test("o TI cria uma conta, troca a senha, desativa e reativa; cada ação fica na auditoria sem a senha", async ({ page, context }) => {
  await entrarComo(context, "ti");
  page.on("dialog", (d) => void d.accept());
  await page.goto("/admin/usuarios");
  await expect(conta(page, "marina@exemplo.com")).toContainText("Jogador: Marina");
  await expect(page.getByRole("list", { name: "Contas" })).not.toContainText("suporte@local"); // nem ele se vê
  await acessivel(page, "usuários (TI)");

  const email = `novo-${Date.now()}@local`;
  await page.getByRole("button", { name: "Criar usuário" }).click();
  const d = page.getByRole("dialog");
  await d.getByLabel("E-mail").fill(email);
  await d.getByLabel("Senha inicial").fill("curta");
  await d.getByRole("button", { name: "Criar conta" }).click();
  await expect(d.getByText("Conta criada")).toHaveCount(0); // senha curta não passa
  await d.getByRole("button", { name: "Gerar senha" }).click();
  const senha = await d.getByLabel("Senha inicial").inputValue();
  expect(senha).toMatch(/^\w{4}(-\w{4}){3}$/);
  await acessivel(page, "criar usuário");
  await d.getByRole("button", { name: "Criar conta" }).click();
  await expect(d).toContainText("Conta criada: já pode entrar.");
  await expect(d).toContainText(senha);
  await d.getByRole("button", { name: "Concluir" }).click();
  await expect(conta(page, email)).toContainText("Nunca entrou");

  await conta(page, email).getByRole("button", { name: "Trocar senha" }).click();
  await d.getByLabel("Nova senha").fill("Outra-senha-22");
  await d.getByRole("button", { name: "Trocar senha" }).click();
  await expect(d).toContainText("As sessões abertas dessa conta foram encerradas.");
  await d.getByRole("button", { name: "Concluir" }).click();

  await conta(page, email).getByRole("button", { name: "Desativar" }).click();
  await expect(conta(page, email)).toContainText("Desativada");
  await page.getByRole("button", { name: /^Desativadas/ }).click();
  await expect(conta(page, "antigo@exemplo.com")).toBeVisible();
  await expect(conta(page, "marina@exemplo.com")).toHaveCount(0);
  await conta(page, email).getByRole("button", { name: "Reativar" }).click();
  await expect(conta(page, email)).toHaveCount(0);

  await page.getByRole("button", { name: /^Todas/ }).click();
  await page.getByLabel("Buscar por e-mail").fill(email);
  await expect(conta(page, email)).toHaveCount(1);
  await expect(page.getByRole("list", { name: "Contas" }).getByRole("listitem")).toHaveCount(1);

  await page.goto("/admin/auditoria");
  for (const acao of ["Usuário criado", "Senha de usuário trocada", "Conta desativada", "Conta reativada"]) await expect(page.getByRole("row").filter({ hasText: email }).filter({ hasText: acao })).toContainText("conta do TI");
  await expect(page.locator("main")).not.toContainText(senha);
});

test("administrador comum não vê o TI nem consegue agir sobre contas", async ({ page }) => {
  await page.goto("/admin/usuarios");
  await expect(conta(page, "marina@exemplo.com")).toBeVisible();
  await acessivel(page, "usuários (administrador)");
  for (const nome of ["Criar usuário", "Trocar senha", "Desativar", "Trocar a minha senha"]) await expect(page.getByRole("button", { name: nome, exact: true })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "Observabilidade" })).toHaveCount(0);
  await page.getByLabel("Buscar por e-mail").fill("suporte");
  await expect(page.getByText("Nenhuma conta com esse filtro.")).toBeVisible();
  const r = await page.request.post("/api/admin/users", { data: { email: "x@local", password: "Senha-provisoria-1" } });
  expect(r.status()).toBe(404);
  await page.goto("/admin/auditoria");
  await expect(page.getByRole("heading", { name: "Auditoria administrativa" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText(/suporte@local|conta do TI/);
});

test("observabilidade: administrador comum e os demais recebem 404; sem sessão, vai para o login", async ({ browser }) => {
  for (const quem of [null, "comum"] as const) {
    const c = await browser.newContext(); if (quem) await entrarComo(c, quem);
    expect((await c.request.get("/observabilidade")).status(), String(quem)).toBe(404);
    expect((await c.request.get("/api/observabilidade?periodo=7d")).status(), String(quem)).toBe(404);
    await c.close();
  }
  const c = await browser.newContext(); await entrarComo(c, "ninguem");
  const page = await c.newPage(); await page.goto("/observabilidade");
  await expect(page).toHaveURL(/\/login\?next=/);
  expect((await c.request.get("/api/observabilidade")).status()).toBe(401);
  await c.close();
});

test("o TI abre a observabilidade pelo menu da administração e volta", async ({ page, context }) => {
  await entrarComo(context, "ti");
  await page.goto("/admin/usuarios");
  await page.getByRole("link", { name: "Observabilidade" }).click();
  await expect(page).toHaveURL(/\/observabilidade$/);
  await expect(page.getByRole("heading", { name: "Visitas ao longo do tempo" })).toBeVisible();
  await expect(page.locator("body")).not.toContainText("suporte@local");
  await page.getByRole("link", { name: "Administração" }).click();
  await expect(page).toHaveURL(/\/admin$/);
});

test("tela inicial do jogo: só quem tem acesso vê o botão Observabilidade, que abre o painel e volta", async ({ browser }) => {
  for (const [quem, tem] of [[null, false], ["comum", false], ["ninguem", false], ["ti", true], ["dono", true]] as const) {
    const c = await browser.newContext({ viewport: { width: 360, height: 740 }, reducedMotion: "reduce" }); if (quem) await entrarComo(c, quem);
    const page = await c.newPage();
    await page.goto("/jogo");
    await expect(page.getByRole("link", { name: quem === "ninguem" ? "Entrar / perfil" : "Meu perfil" }), String(quem)).toBeVisible(); // a conta já chegou à tela
    const botao = page.getByRole("link", { name: "Observabilidade" });
    await expect(botao, String(quem)).toHaveCount(tem ? 1 : 0);
    if (tem) {
      const menu = page.getByRole("navigation", { name: "Menu principal" });
      expect((await menu.locator("a, button").allInnerTexts()).map((t) => t.trim()).slice(0, 4)).toEqual(["Nova partida", "Continuar", "Configurações", "Observabilidade"]); // no menu, à vista
      const [o, cfg] = await Promise.all([botao.boundingBox(), page.getByRole("button", { name: "Configurações" }).boundingBox()]);
      expect([o!.x, o!.width, o!.height]).toEqual([cfg!.x, cfg!.width, cfg!.height]); // do mesmo tamanho dos outros
      await semRolagemLateral(page); await acessivel(page, `tela inicial (${quem})`);
      await botao.click();
      await expect(page).toHaveURL(/\/observabilidade$/);
      await expect(page.getByRole("heading", { name: "Visitas ao longo do tempo" })).toBeVisible();
      await page.getByRole("link", { name: "Abrir o jogo" }).click();
      await expect(page).toHaveURL(/\/jogo$/);
    }
    await c.close();
  }
});

for (const [nome, viewport] of [["computador", { width: 1440, height: 900 }], ["celular", { width: 390, height: 844 }]] as const) {
  test(`observabilidade no ${nome}: todos os períodos, tabela e dica, sem erro nem rolagem lateral`, async ({ page, context }) => {
    const erros: string[] = [];
    page.on("console", (m) => { if (m.type() === "error") erros.push(m.text()); }); page.on("pageerror", (e) => erros.push(e.message));
    await page.setViewportSize(viewport); await entrarComo(context, "dono");
    await page.goto("/observabilidade");
    for (const periodo of ["Últimas 24 h", "30 dias", "90 dias", "7 dias"]) {
      const resposta = page.waitForResponse((r) => r.url().includes("/api/observabilidade?periodo=") && r.ok());
      await page.getByRole("button", { name: periodo }).click();
      await resposta;
      await expect(page.getByRole("button", { name: periodo })).toHaveAttribute("aria-pressed", "true");
      await expect(page.getByRole("heading", { name: "Visitas ao longo do tempo" })).toBeVisible();
      await semRolagemLateral(page);
    }
    await expect(page.getByRole("link", { name: "Ligar agora" })).toHaveAttribute("href", "/login/mfa?next=/observabilidade"); // conta sem segundo fator
    await expect(page.getByText("Terminou a fase 7")).toBeVisible();
    const grafico = page.getByRole("img", { name: /Maior movimento/ });
    await grafico.scrollIntoViewIfNeeded(); const b = (await grafico.boundingBox())!;
    await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2);
    await expect(page.locator(".fixed").filter({ hasText: "Visitantes únicos" })).toBeVisible();
    await page.mouse.move(0, 0);
    await page.getByRole("button", { name: "Ver tabela" }).first().click();
    await expect(page.getByRole("region", { name: "Tabela: Visitas ao longo do tempo" }).getByRole("row")).toHaveCount(8);
    await acessivel(page, `observabilidade ${nome}`);
    await page.reload();
    await expect(page.getByRole("button", { name: "7 dias" })).toHaveAttribute("aria-pressed", "true"); // lembra o período
    expect(erros).toEqual([]);
  });
}
