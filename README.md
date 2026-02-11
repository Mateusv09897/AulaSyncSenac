# Gerador de Aulas SENAC (MVP)

Sistema web full-stack para gerar automaticamente **Plano de Aula SENAC (Ação 1 → Reflexão → Ação 2)** e **deck PPTX** com imagens da web e créditos.

## Stack escolhida
- **Frontend:** Next.js 14 + React + Tailwind
- **Backend:** FastAPI (Python)
- **Parser PDF:** `pdfplumber`
- **PPTX:** `python-pptx`
- **Busca web:** `httpx` (YouTube API opcional + fallback)
- **Persistência MVP:** JSON em filesystem

## Arquitetura (camadas)

```txt
frontend/
  app/page.tsx                  # UI, sidebar e ações gerar/baixar
backend/
  app/main.py                   # bootstrap FastAPI
  app/routes/api.py             # rotas REST
  app/services/pdf_parser.py    # parser PDF -> UCs
  app/services/plan_generator.py# geração plano SENAC
  app/services/slides_generator.py # roteiro 10-18 slides
  app/services/web_search.py    # vídeos, links, imagens + cache
  app/services/pptx_builder.py  # composição PPTX + logo + créditos
  app/services/storage.py       # util JSON
  data/knowledge_base.json      # base estruturada de UCs
  assets/senac_logo.png         # logo aplicada em todos slides
  cache/images/                 # cache por hash de URL
  generated/                    # plano/slides/pptx gerados
```

Fluxo:
1. `parse-pdf` extrai UCs/indicadores/conhecimentos do PDF e grava JSON.
2. `generate-plan` monta plano SENAC + recursos web.
3. `generate-slides` cria roteiro, busca imagens (cache) e monta PPTX com logo em todos os slides.
4. `download-pptx` baixa o arquivo final.

## Modelo de dados JSON

### UC
```json
{
  "id": "UC11",
  "titulo": "Executar teste e implantação de aplicativos computacionais",
  "carga_horaria_min": "60h",
  "carga_horaria_max": "60h",
  "indicadores": ["..."],
  "conhecimentos": ["..."]
}
```

### Plano de aula
```json
{
  "uc_id": "UC11",
  "tema": "Técnicas de caixa preta e caixa branca",
  "objetivos": ["..."],
  "competencias": ["..."],
  "etapas": [
    {"nome": "Ação 1", "objetivo": "...", "duracao": "25%", "dinamicas": ["..."], "entregaveis": ["..."], "criterios_avaliacao": ["..."]}
  ],
  "recursos": [{"titulo": "...", "url": "...", "tipo": "youtube"}]
}
```

### Roteiro de slides + assets
```json
{
  "roteiro": [
    {"titulo": "...", "bullets": ["..."], "imageQuery": "software testing", "iconQuery": "bug", "tipo": "conteudo"}
  ],
  "assets": [
    {"query": "software testing", "local_path": "cache/images/xxxx.jpg", "source": "Unsplash Source", "author": "Unknown", "license": "...", "url": "..."}
  ],
  "pptx_path": "generated/plano_UC11_YYYYMMDD_HHMMSS.pptx"
}
```

## API (especificação)

### `POST /api/parse-pdf`
Body:
```json
{"pdf_path": "./Plano_de_Curso.pdf"}
```
Response:
```json
{"ucs": 16, "knowledge_base": "data/knowledge_base.json"}
```

### `GET /api/ucs`
Retorna lista de UCs carregadas.

### `POST /api/generate-plan`
Body:
```json
{
  "uc_id": "UC11",
  "tema": "Técnicas de caixa preta e caixa branca",
  "duracao": "4h",
  "publico_alvo": "16+",
  "nivel": "iniciante",
  "idioma": "pt-BR"
}
```

### `POST /api/search-assets`
Body:
```json
{"queries": ["software testing", "team discussion"]}
```

### `POST /api/generate-slides`
Body:
```json
{"plano": {"..."}, "estilo": "moderno"}
```

### `GET /api/download-pptx?path=<generated_file_path>`
Baixa o `.pptx`.

## Regras de qualidade implementadas
- 12 slides por padrão (dentro de 10–18).
- Máximo de 7 bullets por slide.
- Slide de objetivos, conceitos, comparação, exemplo prático, atividade, resumo e créditos.
- Imagem em ~70% dos slides (busca de queries dos primeiros slides).
- Logo SENAC em todos os slides no canto inferior direito com tamanho/margem constantes.
- Se imagem falhar: segue sem imagem (placeholder lógico) sem quebrar geração.

## Exemplo pronto (UC11)
1. Selecione **UC11**.
2. Tema: **Técnicas de caixa preta e caixa branca**.
3. Clique **Gerar Plano**.
4. Clique **Gerar Slides**.
5. Clique **Baixar PPTX**.

## Como executar (dev)

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Abrir: `http://localhost:3000`

## Build/produção

```bash
# frontend
cd frontend
npm run build
npm run start

# backend
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Variáveis de ambiente
Backend (`backend/.env`):
```env
YOUTUBE_API_KEY=seu_token_opcional
```

Frontend (`frontend/.env.local`):
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## Limites e observações
- Busca YouTube usa Data API quando `YOUTUBE_API_KEY` estiver definida; sem isso, usa fallback de links de busca.
- Download de imagens usa endpoint público do Unsplash Source (sujeito a disponibilidade).
- Para produção, recomenda-se trocar por provedores com licença e metadados completos (Wikimedia/Unsplash API/Pexels API).

## Problema ao abrir PR no GitHub ("Arquivos binários não são compatíveis")

Se aparecer esse aviso, normalmente existe conflito em arquivo binário (ex.: logo `.png`) entre sua branch e a branch base.

Neste projeto, a logo não precisa mais ficar versionada no Git: ela é baixada automaticamente em runtime pelo backend.

Passos para corrigir:
```bash
# atualize sua branch
git pull --rebase origin <sua-branch>

# se houver conflito no logo binário, remova do índice
git rm --cached backend/assets/senac_logo.png || true

# garanta que binários de assets não sejam versionados
echo "backend/assets/*.png" >> .gitignore

git add .gitignore
git commit -m "chore: evitar conflito de binário da logo no PR"
git push
```

Depois disso, reabra a PR que o GitHub deve conseguir comparar/mesclar normalmente.
