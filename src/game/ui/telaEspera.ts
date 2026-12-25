/** O painel "Espera média" da recepção, desenhado igual na sala 3D (textura) e no modo 2D (canvas sobre a foto). */
export const TELA_ESPERA = { w: 512, h: 256 } as const;
export function desenharEspera(g: CanvasRenderingContext2D, minutos: number) {
  g.fillStyle = "#0e1a3a"; g.fillRect(0, 0, 512, 256); g.textAlign = "center";
  g.fillStyle = "#8fd0ff"; g.font = "700 40px system-ui"; g.fillText("ESPERA MÉDIA", 256, 80);
  g.fillStyle = minutos > 80 ? "#ff7a6b" : minutos > 50 ? "#ffd85a" : "#6ff0a6"; g.font = "800 110px system-ui"; g.fillText(`${Math.round(minutos)} min`, 256, 200);
}
