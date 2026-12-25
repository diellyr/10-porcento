import { describe, expect, it } from "vitest";
import { porExtenso, speechText } from "@/game/audio/speech";

describe("texto para voz (pt-BR)", () => {
  it("números por extenso", () => {
    expect(porExtenso(0)).toBe("zero");
    expect(porExtenso(21)).toBe("vinte e um");
    expect(porExtenso(100)).toBe("cem");
    expect(porExtenso(130)).toBe("cento e trinta");
    expect(porExtenso(1000)).toBe("mil");
    expect(porExtenso(2150)).toBe("dois mil cento e cinquenta");
    expect(porExtenso(1_200_000)).toBe("um milhão e duzentos mil");
  });
  it("valores, percentuais, horas e siglas", () => {
    expect(speechText("R$ 130 mil")).toBe("cento e trinta mil de reais".replace(" de reais", " reais"));
    expect(speechText("R$ 1,4 milhão")).toBe("um vírgula quatro milhão de reais");
    expect(speechText("R$ 24 milhões")).toBe("vinte e quatro milhões de reais");
    expect(speechText("6,5%")).toBe("seis vírgula cinco por cento");
    expect(speechText("às 3h")).toBe("às três horas");
    expect(speechText("94 min")).toBe("noventa e quatro minutos");
    expect(speechText("A UPA e o CNPJ")).toBe("A Upa e o C N P J");
    expect(speechText("R$ 93.600,00")).toBe("noventa e três mil e seiscentos reais");
    expect(speechText("R$ 1,4 mi e R$ 24 mi")).toBe("um vírgula quatro milhão de reais e vinte e quatro milhões de reais");
  });
  it("decimais, siglas da saúde e nomes de empresa", () => {
    expect(speechText("a 2,8 vezes o preço")).toBe("a dois vírgula oito vezes o preço");
    expect(speechText("0,20% do PIB")).toBe("zero vírgula vinte por cento do Pib");
    expect(speechText("0,05%")).toBe("zero vírgula zero cinco por cento");
    expect(speechText("A UBS, uma OS e a CIR")).toBe("A U B S, uma O S e a Cir");
    expect(speechText("“Hospital 4.0”, com gráfico em 3D!")).toBe('"Hospital quatro ponto zero", com gráfico em três D!');
    expect(speechText("Dr. Heitor, da Zelo & Cia. É só assinar.")).toBe("Doutor Heitor, da Zelo e Companhia. É só assinar.");
  });
});
