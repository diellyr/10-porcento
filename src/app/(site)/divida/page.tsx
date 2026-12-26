import type { Metadata } from "next";
import { Explorer } from "@/components/explorer";
import { Container, PageHeader } from "@/components/ui/primitives";

export const metadata: Metadata = { title: "Dívida", description: "Evolução da dívida consolidada da União, dos estados e dos municípios." };

export default function Page() {
  return (
    <Container className="py-10 sm:py-14">
      <PageHeader eyebrow="Dívida" title="Quanto o governo deve" subtitle="Dívida consolidada da União, dos estados e dos municípios, como cada governo declara no Relatório de Gestão Fiscal. Os valores são nominais e referem-se ao fim de cada período." />
      <Explorer preset="debt" />
    </Container>
  );
}
