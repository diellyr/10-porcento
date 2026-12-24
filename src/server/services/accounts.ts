import { AppError } from "../core/errors";
import type { Account, AccountFilter, AccountList, IAccountRepository, ISourceRegistry, Role } from "../core/interfaces";
import type { SessionUser } from "../auth";

/** Mesmo formato aceito pelo Supabase Auth: permite contas internas sem domínio, como `nome@local`. */
const EMAIL = /^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$/;
export const MIN_PASSWORD = 8;

/**
 * Regras das contas. O superadmin cria, troca senha e desativa; administradores comuns só promovem e rebaixam.
 * Para todos — inclusive para ele mesmo — o superadmin "não existe": nunca é listado nem pode ser alvo de nada aqui.
 */
export class AccountService {
  constructor(private deps: { accounts: IAccountRepository; registry: Pick<ISourceRegistry, "audit"> }) {}

  list(o: { search?: string; filter?: AccountFilter; limit: number; offset?: number }): Promise<AccountList> {
    return this.deps.accounts.list(o);
  }

  async setRole(actor: SessionUser, id: string, role: Role) {
    const target = await this.target(id);
    if (target.role === role) return;
    // O superadmin continua administrando o site mesmo sem outros administradores; entre os comuns, sempre sobra um.
    if (role === "user" && !actor.superadmin && !target.disabled && (await this.deps.accounts.list({ limit: 1 })).summary.activeAdmins <= 1) {
      throw new AppError("VALIDATION", "não é possível remover o último administrador");
    }
    await this.deps.accounts.setRole(id, role);
    await this.audit(actor, "user.role_changed", id, { from: target.role, to: role });
  }

  async create(actor: SessionUser, input: { email: string; password: string; role: Role }) {
    const email = input.email.trim().toLowerCase();
    if (email.length > 254 || !EMAIL.test(email)) throw new AppError("VALIDATION", "Escreva um e-mail válido (ex.: nome@dominio.com).");
    checkPassword(input.password);
    const { id } = await this.deps.accounts.create({ email, password: input.password });
    if (input.role === "admin") await this.deps.accounts.setRole(id, "admin");
    await this.audit(actor, "user.created", id, { email, role: input.role }); // a senha nunca é registrada
    return { id, email };
  }

  async setPassword(actor: SessionUser, id: string, password: string) {
    const target = await this.target(id);
    checkPassword(password);
    await this.deps.accounts.setPassword(id, password);
    await this.audit(actor, "user.password_reset", id, { email: target.email });
  }

  async setDisabled(actor: SessionUser, id: string, disabled: boolean) {
    const target = await this.target(id);
    if (target.disabled === disabled) return;
    await this.deps.accounts.setDisabled(id, disabled);
    await this.audit(actor, disabled ? "user.disabled" : "user.enabled", id, { email: target.email });
  }

  private async target(id: string): Promise<Account> {
    const a = await this.deps.accounts.get(id);
    if (!a || a.superadmin) throw new AppError("NOT_FOUND", "usuário não existe");
    return a;
  }

  private audit(actor: SessionUser, action: string, targetId: string, details: Record<string, unknown>) {
    return this.deps.registry.audit({ actorId: actor.id, actorEmail: actor.email, action, targetType: "user", targetId, details });
  }
}

function checkPassword(p: string) {
  if (p.length < MIN_PASSWORD) throw new AppError("VALIDATION", `A senha precisa ter pelo menos ${MIN_PASSWORD} caracteres.`);
  if (new TextEncoder().encode(p).length > 72) throw new AppError("VALIDATION", "A senha pode ter no máximo 72 caracteres."); // limite do bcrypt usado pelo Auth
}
