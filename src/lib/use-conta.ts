"use client";
import { useCallback, useEffect, useState } from "react";
import { supabaseBrowser } from "./supabase-browser";

/** O próprio serviço de login distingue a conta desativada; os outros erros não revelam se o e-mail existe. */
export const erroDeLogin = (e: unknown) =>
  (e as { code?: string } | null)?.code === "user_banned" ? "Esta conta está desativada. Fale com o administrador do site." : "E-mail ou senha incorretos.";

/** Conta atualmente conectada (se houver) e a ação de sair para entrar com outra conta. */
export function useConta() {
  const [email, setEmail] = useState<string | null>(null);
  const [pronto, setPronto] = useState(false);
  useEffect(() => {
    let vivo = true;
    (async () => { try { const { data } = await supabaseBrowser().auth.getUser(); if (vivo) setEmail(data.user?.email ?? null); } catch { /* sem Supabase ou sem sessão */ } if (vivo) setPronto(true); })();
    return () => { vivo = false; };
  }, []);
  const sair = useCallback(async () => { try { await supabaseBrowser().auth.signOut(); } catch { /* sem sessão */ } setEmail(null); }, []);
  return { email, pronto, sair };
}
