# temporário: anota no registro a hora de cada pedido, de cada chegada e de quando a barra some (sai no próximo commit)
p="tests/e2e/jogo.spec.ts"; s=open(p,encoding="utf8").read(); a="  const vez: string[] = [], nome = (u: string) =>"; assert s.count(a)==1
s=s.replace(a,"  const t0 = Date.now(), seg = () => ((Date.now() - t0) / 1000).toFixed(1); const anota = (o: string) => (r: { url(): string }) => { if (/\\/jogo\\/3d\\//.test(r.url())) console.log(seg(), o, r.url().replace(/.*\\//, \"\").replace(/\\?.*/, \"\")); }; page.on(\"request\", anota(\"PEDE\")); page.on(\"requestfinished\", anota(\"CHEGOU\"));\n"+a)
b="  await rede(-1); const doResto"; assert s.count(b)==1
s=s.replace(b,"  console.log(seg(), \"BARRA SUMIU\");\n"+b); open(p,"w",encoding="utf8").write(s)
