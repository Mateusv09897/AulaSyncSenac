"use client";

import { useEffect, useMemo, useState } from "react";

type UC = {
  id: string;
  titulo: string;
  conhecimentos: string[];
};

type LessonPlan = any;
type SlidesResult = any;

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export default function HomePage() {
  const [ucs, setUcs] = useState<UC[]>([]);
  const [ucId, setUcId] = useState("UC11");
  const [tema, setTema] = useState("Técnicas de caixa preta e caixa branca");
  const [duracao, setDuracao] = useState("4h");
  const [publicoAlvo, setPublicoAlvo] = useState("16+");
  const [nivel, setNivel] = useState("iniciante");
  const [idioma, setIdioma] = useState("pt-BR");
  const [estilo, setEstilo] = useState("moderno");
  const [plano, setPlano] = useState<LessonPlan | null>(null);
  const [slides, setSlides] = useState<SlidesResult | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch(`${API}/ucs`).then((r) => r.json()).then(setUcs).catch(() => setUcs([]));
  }, []);

  const conhecimentos = useMemo(() => {
    return ucs.find((u) => u.id === ucId)?.conhecimentos || [];
  }, [ucs, ucId]);

  async function gerarPlano() {
    setLoading(true);
    try {
      const res = await fetch(`${API}/generate-plan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ uc_id: ucId, tema, duracao, publico_alvo: publicoAlvo, nivel, idioma }),
      });
      setPlano(await res.json());
      setSlides(null);
    } finally {
      setLoading(false);
    }
  }

  async function gerarSlides() {
    if (!plano) return;
    setLoading(true);
    try {
      const res = await fetch(`${API}/generate-slides`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ plano, estilo }),
      });
      setSlides(await res.json());
    } finally {
      setLoading(false);
    }
  }

  function baixarPptx() {
    if (!slides?.pptx_path) return;
    window.open(`${API}/download-pptx?path=${encodeURIComponent(slides.pptx_path)}`, "_blank");
  }

  return (
    <main className="min-h-screen p-6">
      <h1 className="text-3xl font-bold mb-6">Gerador de Aulas SENAC</h1>
      <div className="grid grid-cols-1 lg:grid-cols-[360px,1fr] gap-6">
        <aside className="card p-4 space-y-3 h-fit sticky top-4">
          <h2 className="font-semibold text-lg">Configuração</h2>

          <label className="block text-sm">UC</label>
          <select className="w-full border rounded p-2" value={ucId} onChange={(e) => setUcId(e.target.value)}>
            {ucs.map((u) => (
              <option key={u.id} value={u.id}>{u.id} - {u.titulo}</option>
            ))}
          </select>

          <label className="block text-sm">Tema</label>
          <input className="w-full border rounded p-2" list="temas" value={tema} onChange={(e) => setTema(e.target.value)} />
          <datalist id="temas">{conhecimentos.map((c, i) => <option key={i} value={c} />)}</datalist>

          <div className="grid grid-cols-2 gap-2">
            <input className="border rounded p-2" value={duracao} onChange={(e) => setDuracao(e.target.value)} placeholder="Duração" />
            <input className="border rounded p-2" value={publicoAlvo} onChange={(e) => setPublicoAlvo(e.target.value)} placeholder="Público" />
          </div>

          <div className="grid grid-cols-2 gap-2">
            <select className="border rounded p-2" value={nivel} onChange={(e) => setNivel(e.target.value)}>
              <option>iniciante</option><option>intermediário</option><option>avançado</option>
            </select>
            <input className="border rounded p-2" value={idioma} onChange={(e) => setIdioma(e.target.value)} />
          </div>

          <select className="w-full border rounded p-2" value={estilo} onChange={(e) => setEstilo(e.target.value)}>
            <option>moderno</option><option>minimalista</option><option>ilustrado</option>
          </select>

          <div className="space-y-2 pt-2">
            <button onClick={gerarPlano} disabled={loading} className="w-full bg-blue-700 text-white rounded p-2">Gerar Plano</button>
            <button onClick={gerarSlides} disabled={loading || !plano} className="w-full bg-slate-800 text-white rounded p-2">Gerar Slides</button>
            <button onClick={baixarPptx} disabled={!slides} className="w-full bg-orange-500 text-white rounded p-2">Baixar PPTX</button>
          </div>
        </aside>

        <section className="space-y-4">
          <div className="card p-4">
            <h3 className="font-semibold">Plano de Aula</h3>
            {!plano ? <p className="text-slate-500">Nenhum plano gerado.</p> : (
              <pre className="text-xs overflow-auto whitespace-pre-wrap">{JSON.stringify(plano, null, 2)}</pre>
            )}
          </div>

          <div className="card p-4">
            <h3 className="font-semibold">Roteiro de Slides e Assets</h3>
            {!slides ? <p className="text-slate-500">Nenhum slide gerado.</p> : (
              <pre className="text-xs overflow-auto whitespace-pre-wrap">{JSON.stringify(slides, null, 2)}</pre>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}
