"use client";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { registrar, registrarVisita } from "@/lib/observar";

/** Conta visitas e até onde a página inicial é lida (`data-track-section`). Não desenha nada; as regras de privacidade estão em `lib/observar`. */
export function Observador() {
  const caminho = usePathname();
  const anterior = useRef<string | null>(null);
  useEffect(() => {
    if (anterior.current !== caminho) { anterior.current = caminho; registrarVisita(); }
    const secoes = document.querySelectorAll("[data-track-section]");
    if (!secoes.length || !("IntersectionObserver" in window)) return;
    // "Chegou à seção" = o começo dela passou de 65% da altura da tela; não depende do tamanho da seção.
    const io = new IntersectionObserver((itens) => {
      for (const i of itens) if (i.isIntersecting) { io.unobserve(i.target); registrar("section", i.target.getAttribute("data-track-section")!); }
    }, { rootMargin: "0px 0px -35% 0px" });
    secoes.forEach((s) => io.observe(s));
    return () => io.disconnect();
  }, [caminho]);
  return null;
}
