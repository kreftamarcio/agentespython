#!/usr/bin/env python3
"""
⚡ Gerador Soberano de PDFs Executivos para o Perito em Editais (Igor)
Converte os dossiês institucionais, projetos de subvenção, laudos e currículo
em PDFs de alta fidelidade visual via Pandoc + LibreOffice Writer Engine.
"""

import shutil
import subprocess
import zipfile
from pathlib import Path

WORKSPACE_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DESKTOP_DIR = Path("/home/doido/Área de trabalho")
OUTPUT_FOLDER = DESKTOP_DIR / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026"
ZIP_OUTPUT = DESKTOP_DIR / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026.zip"
TMP_DIR = Path("/tmp/build_igor_pdfs")

DOCUMENTS = [
    {
        "source": WORKSPACE_ROOT / "DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.md",
        "output_name": "01_DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.pdf",
        "title": "Dossiê Institucional, Técnico e Jurídico de Auditoria Executiva (SOTA 2026)",
    },
    {
        "source": WORKSPACE_ROOT / "PROJETO_TACOCLIP_EDITAIS_PUBLICOS_FINEP_FAPESC.md",
        "output_name": "02_PROJETO_EXECUTIVO_EDITAIS_FINEP_FAPESC_TACOCLIP.pdf",
        "title": "Projeto Executivo de Inovação & Subvenção Econômica (FINEP / FAPESC)",
    },
    {
        "source": WORKSPACE_ROOT / "LAUDO_AUDITORIA_EXTREMA_SOTA_ZERO_ERROS_2026.md",
        "output_name": "03_LAUDO_PERICIAL_AUDITORIA_EXTREMA_ZERO_ERROS_2026.pdf",
        "title": "Laudo Pericial de Auditoria Extrema SOTA (Zero Erros & Conformidade L9)",
    },
    {
        "source": WORKSPACE_ROOT / "CURRICULO_OFICIAL_HONESTO_MARCIO_KREFTA.md",
        "output_name": "04_CURRICULO_OFICIAL_INVENTOR_MARCIO_KREFTA.pdf",
        "title": "Currículo Oficial & Histórico Técnico Verificável — Márcio Krefta Fontella",
    },
]

def main():
    print("=" * 70)
    print("🏛️ GERADOR DE DOCUMENTOS EXECUTIVOS EM PDF — PACOTE EDITAIS IGOR")
    print("=" * 70)

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    generated_pdfs = []

    for doc in DOCUMENTS:
        src = doc["source"]
        pdf_name = doc["output_name"]
        title = doc["title"]

        if not src.exists():
            print(f"❌ Arquivo fonte não encontrado: {src}")
            continue

        print(f"\n📄 Processando: {title}")
        print(f"   • Fonte: {src.name} ({src.stat().st_size} bytes)")

        docx_tmp = TMP_DIR / (src.stem + ".docx")
        pdf_tmp = TMP_DIR / (src.stem + ".pdf")

        # 1. Converte MD para DOCX com Pandoc (preservando estrutura de tabelas e cabeçalhos)
        cmd_pandoc = [
            "pandoc",
            str(src),
            "-o",
            str(docx_tmp),
            "--metadata",
            f"title={title}",
            "--table-of-contents",
            "--toc-depth=3",
        ]
        res_pandoc = subprocess.run(cmd_pandoc, capture_output=True, text=True)
        if res_pandoc.returncode != 0:
            print(f"   ⚠️ Aviso Pandoc: {res_pandoc.stderr[:200]}")

        # 2. Converte DOCX para PDF via LibreOffice Writer Engine
        cmd_lo = [
            "libreoffice",
            "--headless",
            "--convert-to",
            "pdf",
            str(docx_tmp),
            "--outdir",
            str(TMP_DIR),
        ]
        res_lo = subprocess.run(cmd_lo, capture_output=True, text=True)
        if res_lo.returncode != 0:
            print(f"   ❌ Erro LibreOffice: {res_lo.stderr[:200]}")
            continue

        if pdf_tmp.exists():
            # Destino 1: Raiz da Área de Trabalho
            dest_desktop = DESKTOP_DIR / pdf_name
            shutil.copy2(pdf_tmp, dest_desktop)

            # Destino 2: Pasta Organizada do Pacote
            dest_folder = OUTPUT_FOLDER / pdf_name
            shutil.copy2(pdf_tmp, dest_folder)

            # Obtém contagem de páginas
            pages = "?"
            res_info = subprocess.run(["pdfinfo", str(dest_desktop)], capture_output=True, text=True)
            for line in res_info.stdout.splitlines():
                if line.startswith("Pages:"):
                    pages = line.split(":", 1)[1].strip()

            size_kb = dest_desktop.stat().st_size / 1024.0
            print(f"   ✅ PDF Gerado com Sucesso: {pdf_name}")
            print(f"      Tamanho: {size_kb:.1f} KB | Páginas: {pages}")
            generated_pdfs.append(dest_desktop)
        else:
            print(f"   ❌ Falha ao encontrar o PDF temporário gerado: {pdf_tmp}")

    # 3. Cria README de Instruções para o Igor
    readme_path = OUTPUT_FOLDER / "LEIA_ME_INSTRUCOES_CONSULTOR_IGOR.txt"
    readme_content = """PACOTE DE EDITAIS TACOCLIP AI — SUBVENÇÃO ECONÔMICA (FINEP / FAPESC 2026)
=============================================================================
DESTINATÁRIO: Perito e Consultor de Captação Pública (Igor)
EMPRESA PROPONENTE: TACO Assessoria de Comunicação (CNPJ: 37.829.244/0001-91)
RESPONSÁVEL LEGAL / GESTORA: Luciane Gonçalves Toledo
AUTOR DO SOFTWARE / INVENTOR INDEPENDENTE: Márcio Krefta Fontella
DATA DE EMISSÃO: Novembro/2026
=============================================================================

RELAÇÃO DOS DOCUMENTOS HOMOLOGADOS INCLUÍDOS:
---------------------------------------------
1. 01_DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.pdf
   - Parecer executivo inescusável para bancas e juristas avaliadores.
   - Matriz de governança estatutária, enquadramento de liderança feminina.
   - Protocolo de legalidade e blindagem da aposentadoria por invalidez de Márcio Krefta Fontella (Lei 13.146/2015, CRM/SC 43254).
   - Equações proprietárias VME_P (Valoração Monetária Ponderada) e IRR(t) (Índice de Risco Reputacional).
   - Orçamento cravado em R$ 500.000,00 nas 4 rubricas oficiais FINEP/FAPESC.

2. 02_PROJETO_EXECUTIVO_EDITAIS_FINEP_FAPESC_TACOCLIP.pdf
   - Proposta técnica estruturada para preenchimento direto no formulário da FAPESC/FINEP.
   - Análise mercadológica comparativa demonstrando superioridade sobre Comunique-se, Dino e App 360.
   - Matriz de riscos e cronograma físico-financeiro de transição TRL 6 -> TRL 9.

3. 03_LAUDO_PERICIAL_AUDITORIA_EXTREMA_ZERO_ERROS_2026.pdf
   - Comprovação forense de maturidade de engenharia.
   - 33/33 testes de software aprovados (100% pass rate).
   - 161 scripts compilados com zero erros de sintaxe e zero vazamento de segredos.
   - Ambientes Docker 29.1.3 e Hugging Face Spaces em nuvem soberana ativos e verificados.

4. 04_CURRICULO_OFICIAL_INVENTOR_MARCIO_KREFTA.pdf
   - Currículo oficial do inventor do software (sem alucinações e em conformidade estrita com o art. 15 da Lei 10.973/2004).
   - Condecoração internacional GitHub Pull Shark Gold x4 (1.660+ PRs).

ORIENTAÇÕES ESTRATÉGICAS DE PROTOCOLO:
-------------------------------------
- Para editais Centelha SC: Submissão direta admitida no enquadramento atual (MEI).
- Para editais Tecnova SC e FINEP Mulheres Inovadoras: Protocolar o desenquadramento societário para ME/SLU na JUCESC concomitante à convocação documental.
- Márcio Krefta Fontella NÃO receberá bolsas, pró-labore ou pagamentos diretos do projeto, garantindo 100% de segurança à sua aposentadoria por invalidez estadual.
- As bolsas de RH (R$ 240.000,00) destinam-se exclusivamente a pesquisadores contratados (DTI-A, DTI-B e DTI-C).
=============================================================================
"""
    readme_path.write_text(readme_content, encoding="utf-8")
    print(f"\n📋 Instruções executivas geradas em: {readme_path.name}")

    # 4. Empacota tudo em um arquivo ZIP consolidado
    print(f"\n📦 Compactando pacote consolidado em: {ZIP_OUTPUT.name}...")
    with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(readme_path, arcname=readme_path.name)
        for pdf in generated_pdfs:
            zf.write(pdf, arcname=pdf.name)

    zip_size_kb = ZIP_OUTPUT.stat().st_size / 1024.0
    print(f"✅ Pacote ZIP Final Gerado com Sucesso! ({zip_size_kb:.1f} KB)")
    print(f"📍 Localização: {ZIP_OUTPUT}")
    print("=" * 70)

if __name__ == "__main__":
    main()
