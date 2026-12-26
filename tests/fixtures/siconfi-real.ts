/**
 * Linhas OFICIAIS da API do SICONFI (Tesouro Nacional), copiadas das respostas de 26/12/2026 sem mudar nenhum valor; só foram
 * escolhidas as poucas linhas que cada teste usa. Cada linha: coluna, cod_conta, conta, valor.
 */
type Linha = readonly [coluna: string, codConta: string, conta: string, valor: number];
const abre = (linhas: readonly Linha[]) => linhas.map(([coluna, cod_conta, conta, valor]) => ({ rotulo: "Padrão", coluna, cod_conta, conta, valor }));

/** Receita da União, 2025: as deduções vêm com sinal negativo. */
export const RECEITA_UNIAO_2025 = abre([
  ["Receitas Brutas Realizadas", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", 3119324888439.1],
  ["Outras Deduções da Receita", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", -137526071824.7],
  ["Receitas Brutas Realizadas", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", 1191926021901.51],
  ["Outras Deduções da Receita", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", -45434321185.57],
  ["Receitas Brutas Realizadas", "RO1.2.0.0.00.0.0", "1.2.0.0.00.0.0 - Contribuições", 1527116065356.02],
  ["Outras Deduções da Receita", "RO1.2.0.0.00.0.0", "1.2.0.0.00.0.0 - Contribuições", -39231825512.04],
  ["Receitas Brutas Realizadas", "RO2.0.0.0.00.0.0", "2.0.0.0.00.0.0 - Receitas de Capital", 2723084892561.19],
  ["Outras Deduções da Receita", "RO2.0.0.0.00.0.0", "2.0.0.0.00.0.0 - Receitas de Capital", -10134774263.65],
  ["Receitas Brutas Realizadas", "RO2.1.0.0.00.0.0", "2.1.0.0.00.0.0 - Operações de Crédito", 2464005731342.97],
  ["Outras Deduções da Receita", "RO2.1.0.0.00.0.0", "2.1.0.0.00.0.0 - Operações de Crédito", -10651336.58],
]);

/** Receita da União, 2021: as deduções vêm com sinal positivo. Há códigos com um zero no meio (1.2.2.0.02). */
export const RECEITA_UNIAO_2021 = abre([
  ["Receitas Brutas Realizadas", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", 2068581552329.84],
  ["Outras Deduções da Receita", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", 82423418235.12],
  ["Receitas Brutas Realizadas", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", 756094995279.17],
  ["Outras Deduções da Receita", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", 45354269151.72],
  ["Receitas Brutas Realizadas", "RO1.2.0.0.00.0.0", "1.2.0.0.00.0.0 - Contribuições", 1008039392126.61],
  ["Outras Deduções da Receita", "RO1.2.0.0.00.0.0", "1.2.0.0.00.0.0 - Contribuições", 6665631578.17],
  ["Receitas Brutas Realizadas", "RO1.2.2.0.00.0.0", "1.2.2.0.00.0.0 - Contribuições Econômicas", 26668260938.99],
  ["Outras Deduções da Receita", "RO1.2.2.0.00.0.0", "1.2.2.0.00.0.0 - Contribuições Econômicas", -294706130.9],
  ["Receitas Brutas Realizadas", "RO1.2.2.0.02.0.0", "1.2.2.0.02.0.0 - Contribuição de Lojas Francas, Entrepostos Aduaneiros e Depósitos Alfandegários", 35190089.25],
  ["Outras Deduções da Receita", "RO1.2.2.0.02.0.0", "1.2.2.0.02.0.0 - Contribuição de Lojas Francas, Entrepostos Aduaneiros e Depósitos Alfandegários", 33179993.69],
  ["Receitas Brutas Realizadas", "RO1.2.2.0.05.0.0", "1.2.2.0.05.0.0 - Cota-Parte do Adicional ao Frete para a Renovação da Marinha Mercante - AFRMM", 13514533550.59],
  ["Outras Deduções da Receita", "RO1.2.2.0.05.0.0", "1.2.2.0.05.0.0 - Cota-Parte do Adicional ao Frete para a Renovação da Marinha Mercante - AFRMM", 441925860.42],
  ["Receitas Brutas Realizadas", "RO2.0.0.0.00.0.0", "2.0.0.0.00.0.0 - Receitas de Capital", 2270949510759.79],
  ["Outras Deduções da Receita", "RO2.0.0.0.00.0.0", "2.0.0.0.00.0.0 - Receitas de Capital", 7891061906.73],
  ["Receitas Brutas Realizadas", "RO2.1.0.0.00.0.0", "2.1.0.0.00.0.0 - Operações de Crédito", 2030941843292.62],
  ["Outras Deduções da Receita", "RO2.1.0.0.00.0.0", "2.1.0.0.00.0.0 - Operações de Crédito", 129948708.5],
]);

/** Receita do Estado de São Paulo, 2025: o FUNDEB sai do total; o bloco 7 (RI) é dinheiro que circula entre órgãos do próprio estado. */
export const RECEITA_SP_2025 = abre([
  ["Receitas Brutas Realizadas", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", 391843249289.61],
  ["Deduções - FUNDEB", "RO1.0.0.0.00.0.0", "1.0.0.0.00.0.0 - Receitas Correntes", 41120790900.41],
  ["Receitas Brutas Realizadas", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", 308817766033.1],
  ["Deduções - FUNDEB", "RO1.1.0.0.00.0.0", "1.1.0.0.00.0.0 - Impostos, Taxas e Contribuições de Melhoria", 40417626862.79],
  ["Receitas Brutas Realizadas", "RO1.7.0.0.00.0.0", "1.7.0.0.00.0.0 - Transferências Correntes", 45088462396.09],
  ["Deduções - FUNDEB", "RO1.7.0.0.00.0.0", "1.7.0.0.00.0.0 - Transferências Correntes", 703164037.62],
  ["Receitas Brutas Realizadas", "RO2.0.0.0.00.0.0", "2.0.0.0.00.0.0 - Receitas de Capital", 8224059747.51],
  ["Receitas Brutas Realizadas", "RI7.0.0.0.00.0.0", "7.0.0.0.00.0.0 - Receitas Correntes", 12697501712.43],
]);

/** Receita do Estado de São Paulo, 2016: formato antigo, com dois dígitos nos últimos grupos. */
export const RECEITA_SP_2016 = abre([
  ["Receitas Brutas Realizadas", "RO1.0.0.0.00.00.00", "1.0.0.0.00.00.00 - Receitas Correntes", 184208379552.26],
  ["Receitas Brutas Realizadas", "RO1.2.0.0.00.00.00", "1.2.0.0.00.00.00 - Receitas de Contribuições", 5748751200.13],
  ["Receitas Brutas Realizadas", "RO1.2.1.0.00.00.00", "1.2.1.0.00.00.00 - Contribuições Sociais", 5748751200.13],
  ["Receitas Brutas Realizadas", "RO1.2.1.0.29.00.00", "1.2.1.0.29.00.00 - Contribuições para o Regime Próprio de Previdência do Servidor Público", 4631793751.58],
  ["Receitas Brutas Realizadas", "RO1.2.1.0.29.01.00", "1.2.1.0.29.01.00 - Contribuição Patronal de Servidor Ativo Civil para o Regime Próprio", 228681123.07],
]);

/** Despesa por natureza do Estado de São Paulo, 2025: DO é o grupo inteiro; DI, modalidade 91, é o pago a órgãos do próprio estado. */
export const NATUREZA_SP_2025 = abre([
  ["Despesas Liquidadas", "DO3.1.00.00.00.00", "3.1.00.00.00 - Pessoal e Encargos Sociais", 153744558649.7],
  ["Despesas Liquidadas", "DI3.1.91.00.00.00", "3.1.91.00.00 - Aplicação Direta Decorrente de Operação entre Órgãos, Fundos e Entidades Integrantes dos Orçamentos Fiscal e da Seguridade Social", 10390855836.73],
  ["Despesas Liquidadas", "DO3.2.00.00.00.00", "3.2.00.00.00 - Juros e Encargos da Dívida", 15491578316.02],
  ["Despesas Liquidadas", "DI3.2.91.00.00.00", "3.2.91.00.00 - Aplicação direta decorrente de operação entre Órgãos, fundos e entidades integrantes dos OFSS", 85587282.19],
  ["Despesas Liquidadas", "DO3.3.00.00.00.00", "3.3.00.00.00 - Outras Despesas Correntes", 164618844359.92],
  ["Despesas Liquidadas", "DI3.3.91.00.00.00", "3.3.91.00.00 - Aplicação Direta Decorrente de Operação entre Órgãos, Fundos e Entidades Integrantes dos Orçamentos Fiscal e da Seguridade Social", 2174639135.9],
  ["Despesas Liquidadas", "DO4.4.00.00.00.00", "4.4.00.00.00 - Investimentos", 11939191762.84],
  ["Despesas Liquidadas", "DI4.4.91.00.00.00", "4.4.91.00.00 - Aplicação Direta Decorrente de Operação entre Órgãos, Fundos e Entidades Integrantes dos Orçamentos Fiscal e da Seguridade Social", 109308233.84],
  ["Despesas Liquidadas", "DO4.5.00.00.00.00", "4.5.00.00.00 - Inversões Financeiras", 10892702376.33],
  ["Despesas Liquidadas", "DI4.5.91.00.00.00", "4.5.91.00.00 - Aplicação Direta Decorrente de Operação entre Órgãos, Fundos e Entidades Integrantes dos Orçamentos Fiscal e da Seguridade Social", 838117329.47],
  ["Despesas Liquidadas", "DO4.6.00.00.00.00", "4.6.00.00.00 - Amortização da Dívida", 12483126125.29],
  ["Despesas Liquidadas", "DI4.6.91.00.00.00", "4.6.91.00.00 - Aplicação direta decorrente de operação entre órgãos, fundos e entidades integrantes dos OFSS", 132217574.11],
  ["Despesas Liquidadas", "DO3.1.90.00.00.00", "3.1.90.00.00 - Aplicações Diretas", 143353702812.97],
  ["Despesas Liquidadas", "DO3.1.90.01.00.00", "3.1.90.01.00 - Aposentadorias do RPPS, Reserva Remunerada e Reformas dos Militares", 50357844327.02],
]);

/** Dívida do Estado de São Paulo, 3º quadrimestre de 2025: um relatório traz os três períodos do ano. */
export const DIVIDA_SP_2025 = abre([
  ["SALDO DO EXERCÍCIO ANTERIOR", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 372192972626.3],
  ["Até o 1º Quadrimestre", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 380851632137.25],
  ["Até o 2º Quadrimestre", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 384243055079.01],
  ["Até o 3º Quadrimestre", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 382603718968.85],
  ["SALDO DO EXERCÍCIO ANTERIOR", "DividaMobiliaria", "Dívida Mobiliária", 153500517.15],
  ["SALDO DO EXERCÍCIO ANTERIOR", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", 317655576689.71],
  ["Até o 1º Quadrimestre", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", 306933956645.12],
  ["Até o 2º Quadrimestre", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", 314792804685.91],
  ["Até o 3º Quadrimestre", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", 330471301118.9],
]);

/** Dívida de Adamantina (SP), 2º semestre de 2025: cidade pequena, relatório simplificado por semestre. */
export const DIVIDA_ADAMANTINA_2025 = abre([
  ["SALDO DO EXERCÍCIO ANTERIOR", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 21357152.59],
  ["Até o 1º Semestre", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 20914818.68],
  ["Até o 2º Semestre", "DividaConsolidada", "DÍVIDA CONSOLIDADA - DC (I)", 22953217.91],
  ["SALDO DO EXERCÍCIO ANTERIOR", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", -69937900.73],
  ["Até o 1º Semestre", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", -97218479.83],
  ["Até o 2º Semestre", "DividaConsolidadaLiquida", "DÍVIDA CONSOLIDADA LÍQUIDA (DCL) (III) = (I - II)", -68925467.28],
]);

/** Cadastro de entes: a esfera vem como letra e os estados vêm com uf "BR". */
export const ENTES = [
  {"cod_ibge": 1, "ente": "União", "uf": null, "esfera": "U", "populacao": 8569324, "cnpj": "00394411000109"},
  {"cod_ibge": 35, "ente": "São Paulo", "uf": "BR", "esfera": "E", "populacao": 46024937, "cnpj": "46379400000150"},
  {"cod_ibge": 53, "ente": "Distrito Federal", "uf": "BR", "esfera": "D", "populacao": 2923369, "cnpj": "00394601000126"},
  {"cod_ibge": 3541000, "ente": "Praia Grande", "uf": "SP", "esfera": "M", "populacao": 368539, "cnpj": "46177531000155"},
  {"cod_ibge": 3541406, "ente": "Presidente Prudente", "uf": "SP", "esfera": "M", "populacao": 234706, "cnpj": "55356653000108"},
  {"cod_ibge": 3548500, "ente": "Santos", "uf": "SP", "esfera": "M", "populacao": 429547, "cnpj": "58200015000183"},
];
